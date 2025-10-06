"""
Encapsulated training loop in a Trainer class.
Handles:
- Loading reactions (features + reference values)
- Forward passes through the NN+DFT model
- Loss computation (per reaction and WTMAD-2)
- Gradient updates
- Periodic checkpointing (TurboMole-style weights)
- Logging + lightweight callbacks
"""

import os, csv, time, logging, random
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np
import psutil
import tensorflow as tf

from data_loading import (
    build_reaction_list, make_feature_matrices, read_grid_points_for_molecule
)
from auxiliary_functions import extract_mols
from callbacks import PrintMeanPredictionCallback, CustomSaveCallback

# Define a type alias for clarity
Reaction = Tuple[str, str, str, tf.Tensor, Dict]


class Trainer:
    """Full training manager for n-LMF models."""

    # Conversion factor: Hartree → kcal/mol
    KCAL = tf.constant(627.5096080305927, dtype=tf.float32)

    def __init__(
        self,
        model,
        optimizer,
        testset_objects,
        s6,
        s8,
        a1,
        a2,
        testset_names,
        testset_paths,
        scale,
        features,
        neg_punish,
        epochs,
        debug_print: bool = False,
    ):
        """Initialize the Trainer with model, optimizer, datasets, and settings."""
        # Neural network model and optimizer
        self.model = model
        self.optimizer = optimizer

        # Build flat reaction list across all test sets
        self.reactions: List[Reaction] = build_reaction_list(
            testset_objects, a1, a2, testset_names
        )

        # D4 dispersion parameters (optional)
        self.s6 = s6
        self.s8 = s8

        # Training parameters
        self.epochs = epochs
        self.testset_paths = testset_paths
        self.scale = scale
        self.testset_names = testset_names
        self.features = features
        self.neg_punish = neg_punish

        # Compute number of reactions per test set (used for normalization)
        self.group_size = {
            name: sum(1 for ts, *_ in self.reactions if ts == name)
            for name in testset_names
        }

        # Track process memory usage for logging
        self.process = psutil.Process(os.getpid())

        # Lightweight callbacks for metrics and model saving
        self.metric_cb = PrintMeanPredictionCallback("training_metrics.txt")
        self.save_cb = CustomSaveCallback(
            base_output_path="weights_epoch", save_frequency=200
        )
        self.metric_cb.set_model(self.model)
        self.save_cb.set_model(self.model)

        # Debug flag to enable verbose output for the first epochs
        self.debug_print = debug_print

    # ──────────────────────────────────────────────────────────
    def _reaction_forward(self, batch: Reaction) -> tf.Tensor:
        """
        Compute prediction and loss for a single reaction.
        Returns per-reaction MAE and predicted LMFs.
        """
        ts_name, _r_id, expr, exp_kcal, d4 = batch
        mols = extract_mols(expr)

        # Collect per-molecule data from precomputed density files
        x_train_full = np.empty((0, 15), dtype=np.float32)
        w_lst, e1e_lst, d4_lst = [], [], []
        for mol in mols:
            # Read one-electron + grid-level data
            e1e, feat, w, *_ = read_grid_points_for_molecule(
                ts_name, mol, self.testset_paths
            )
            # Concatenate features into full dataset
            x_train_full = np.concatenate((x_train_full, feat.T))
            w_lst.append(tf.constant(w, dtype=tf.float32))
            e1e_lst.append(tf.constant(e1e, dtype=tf.float32))
            # D4 dispersion currently disabled; placeholder for future
            d4_lst.append(tf.constant(0.0, dtype=tf.float32))
            # Example for enabling:
            # d4_lst.append(tf.constant(self.s6*d4[mol]['s6'] +
            #                           self.s8*d4[mol]['s8'] +
            #                           d4[mol]['s9'], dtype=tf.float32))

        # Prepare NN inputs: meta features (xm) and field features (xf)
        xm, xf = make_feature_matrices(x_train_full, self.features)
        xm = tf.convert_to_tensor(xm, dtype=tf.float32)
        xf = tf.convert_to_tensor(xf, dtype=tf.float32)

        # Forward pass through NN model
        xc_block, lmf_ = self.model([xm, xf], training=True)

        # Split into spin components and average α/β channels
        exc1, exc2 = tf.split(xc_block[:, 0:1], 2, axis=0)
        y_pred = (exc1 + exc2) / 2.0

        # Aggregate grid contributions to per-molecule total energies
        offset = 0
        e_mol_pred = {}
        for idx, mol in enumerate(mols):
            npts = w_lst[idx].shape[0]
            exc_slice = tf.squeeze(y_pred[offset:offset + npts], axis=-1)
            offset += npts
            # Hartree-level total energy (EXX + correlation + MP2 contribution)
            e_mol_pred[mol] = e1e_lst[idx] + tf.reduce_sum(exc_slice * w_lst[idx])

        # Evaluate reaction energy expression (sum of signed molecular energies)
        expr_tf = expr
        for m in mols:
            expr_tf = expr_tf.replace(f"['{m}']", f"e_mol_pred['{m}']")
        e_react_pred = eval(expr_tf)  # Safe here: expressions are prevalidated
        pred_kcal = e_react_pred * self.KCAL

        # Optional debug: print per-molecule and reaction energies
        if self.debug_print:
            for mol, en in e_mol_pred.items():
                tf.print("raw", mol, en, summarize=-1)
            tf.print(_r_id, (tf.convert_to_tensor(0.0) + e_react_pred) * self.KCAL)

        # Loss = |predicted – reference| in kcal/mol
        loss = tf.abs(pred_kcal - exp_kcal)
        return loss, lmf_, ts_name

    # ──────────────────────────────────────────────────────────
    def train(self, checkpoint_dir: Path = Path(".")):
        """
        Main training loop across epochs.
        Performs:
        - Random reaction shuffling
        - Forward & backward passes
        - Gradient updates
        - Periodic checkpointing and metric logging
        """
        for epoch in range(1, self.epochs + 1):
            # Only print raw energies during first 2 epochs
            self.debug_print = epoch <= 2
            random.shuffle(self.reactions)
            loss_sum = defaultdict(float)

            # Loop through all reactions
            for batch in self.reactions:
                with tf.GradientTape() as tape:
                    loss, lmf_, ts_name = self._reaction_forward(batch)
                    # Scale loss by dataset-specific weight
                    scaled = loss * self.scale[ts_name] / self.group_size[ts_name] / 100

                    # Apply penalty for negative LMF values (non-physical)
                    lmf_penalty_zero = self.neg_punish * tf.reduce_mean(
                        tf.square(tf.nn.relu(-lmf_))
                    )
                    if ts_name != 'FracP':  # Skip for fractional-charge test set
                        scaled += lmf_penalty_zero

                # Compute gradients
                grads = tape.gradient(scaled, self.model.trainable_variables)

                # Debug: count how many gradients are None (e.g., disconnected vars)
                if epoch == 1 and batch is self.reactions[0]:
                    n_none = sum(g is None for g in grads)
                    logging.info("grad debug: %d/%d gradients are None",
                                 n_none, len(grads))

                # Apply gradient updates
                self.optimizer.apply_gradients(
                    zip(grads, self.model.trainable_variables)
                )
                loss_sum[ts_name] += float(loss)

            # Compute mean MAE per test set and overall WTMAD-2
            mean_mae_per_set = {
                ts: loss_sum[ts] / self.group_size[ts]
                for ts in loss_sum
            }
            total_react = sum(self.group_size[ts] for ts in loss_sum)
            mean_mae_per_set["MAE_total"] = sum(loss_sum.values()) / total_react
            self.model.MAE_train = mean_mae_per_set  # Exposed for callbacks

            # Log epoch summary
            self._log_epoch(epoch, loss_sum)

            # Run callbacks for metrics and checkpointing
            self.metric_cb.on_epoch_end(epoch, logs=None)
            self.save_cb.on_epoch_end(epoch, logs=None)

            # Save TurboMole-style checkpoint every 200 epochs
            if epoch == 2 or epoch % 200 == 0:
                self._save_checkpoint(epoch, checkpoint_dir)

        # Save final weights after training
        self.dump_branch_weights(
            self.model,
            base=str(checkpoint_dir / "final_weights"),
            epoch_num="final",
        )

    # ──────────────────────────────────────────────────────────


