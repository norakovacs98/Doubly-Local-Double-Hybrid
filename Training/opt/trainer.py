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

Reaction = Tuple[str, str, str, tf.Tensor, Dict]  # type alias


class Trainer:
    """Full training manager for n-LMF models."""

    # Conversion: Hartree → kcal/mol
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
        # Model & optimizer
        self.model = model
        self.optimizer = optimizer

        # Flat list of all reactions (from multiple test sets)
        self.reactions: List[Reaction] = build_reaction_list(
            testset_objects, a1, a2, testset_names
        )

        # Dispersion params
        self.s6 = s6
        self.s8 = s8

        # Training control
        self.epochs = epochs
        self.testset_paths = testset_paths
        self.scale = scale
        self.testset_names = testset_names
        self.features = features
        self.neg_punish = neg_punish

        # For normalization: number of reactions per test set
        self.group_size = {
            name: sum(1 for ts, *_ in self.reactions if ts == name)
            for name in testset_names
        }

        # System info for logging
        self.process = psutil.Process(os.getpid())

        # Lightweight callbacks: metrics & saving
        self.metric_cb = PrintMeanPredictionCallback("training_metrics.txt")
        self.save_cb   = CustomSaveCallback(
            base_output_path="weights_epoch", save_frequency=200
        )
        self.metric_cb.set_model(self.model)
        self.save_cb.set_model(self.model)

        self.debug_print = debug_print

    # ──────────────────────────────────────────────────────────
    def _reaction_forward(self, batch: Reaction) -> tf.Tensor:
        """
        Compute prediction and loss for a single reaction.

        Parameters
        ----------
        batch : Reaction tuple
            (testset_name, reaction_id, expr, exp_kcal, d4)

        Returns
        -------
        loss : tf.Tensor
            MAE (absolute error) for this reaction (scalar).
        lmf_ : tf.Tensor
            Predicted local mixing functions from NN.
        ts_name : str
            Testset name (for bookkeeping).
        """
        ts_name, _r_id, expr, exp_kcal, d4 = batch
        mols = extract_mols(expr)

        # Collect per-molecule data
        x_train_full = np.empty((0, 15), dtype=np.float32)
        w_lst, e1e_lst, d4_lst = [], [], []
        for mol in mols:
            e1e, feat, w, *_ = read_grid_points_for_molecule(
                ts_name, mol, self.testset_paths
            )
            x_train_full = np.concatenate((x_train_full, feat.T))
            w_lst.append(tf.constant(w, dtype=tf.float32))
            e1e_lst.append(tf.constant(e1e, dtype=tf.float32))
            d4_lst.append(tf.constant(0.0, dtype=tf.float32))  # D4 currently stubbed
            # If real D4 available:
            # d4_lst.append(tf.constant(self.s6*d4[mol]['s6'] +
            #                           self.s8*d4[mol]['s8'] +
            #                           d4[mol]['s9'], dtype=tf.float32))

        # Build NN inputs
        xm, xf = make_feature_matrices(x_train_full, self.features)
        xm = tf.convert_to_tensor(xm, dtype=tf.float32)
        xf = tf.convert_to_tensor(xf, dtype=tf.float32)

        # Model forward pass
        xc_block, lmf_ = self.model([xm, xf], training=True)

        # Split spin-block energies, average
        exc1, exc2 = tf.split(xc_block[:, 0:1], 2, axis=0)
        y_pred = (exc1 + exc2) / 2.0

        # Aggregate to per-molecule energies
        offset = 0
        e_mol_pred = {}
        for idx, mol in enumerate(mols):
            npts = w_lst[idx].shape[0]
            exc_slice = tf.squeeze(y_pred[offset : offset + npts], axis=-1)
            offset += npts
            e_mol_pred[mol] = e1e_lst[idx] + tf.reduce_sum(exc_slice * w_lst[idx]) #+ d4_lst[idx]

        # Evaluate reaction energy expression
        expr_tf = expr
        for m in mols:
            expr_tf = expr_tf.replace(f"['{m}']", f"e_mol_pred['{m}']")
        e_react_pred = eval(expr_tf)  # safe because expr is controlled
        pred_kcal = e_react_pred * self.KCAL

        # Debug printing
        if self.debug_print:
            for mol, en in e_mol_pred.items():
                tf.print("raw", mol, en, summarize=-1)   # Hartree
            tf.print(_r_id, (tf.convert_to_tensor(0.0) + e_react_pred) * self.KCAL)

        # Loss = absolute deviation from reference
        loss = tf.abs(pred_kcal - exp_kcal)
        return loss, lmf_, ts_name

    # ──────────────────────────────────────────────────────────
    def train(self, checkpoint_dir: Path = Path(".")):
        """
        Main epoch loop over all reactions.
        Includes: shuffling, loss computation, grad updates, callbacks.
        """
        for epoch in range(1, self.epochs + 1):
            self.debug_print = epoch <= 2  # print raw energies only first 2 epochs
            random.shuffle(self.reactions)

            loss_sum = defaultdict(float)

            for batch in self.reactions:
                with tf.GradientTape() as tape:
                    loss, lmf_, ts_name = self._reaction_forward(batch)
                    scaled = loss * self.scale[ts_name] / self.group_size[ts_name] / 100

                    # Penalize negative LMFs (non-physical)
                    lmf_penalty_zero = self.neg_punish * tf.reduce_mean(
                        tf.square(tf.nn.relu(-lmf_))
                    )
                    if ts_name != 'FracP':  # skip penalty for fractional-charge set
                        scaled += lmf_penalty_zero

                grads = tape.gradient(scaled, self.model.trainable_variables)

                # Debug once: how many gradients are None?
                if epoch == 1 and batch is self.reactions[0]:
                    n_none = sum(g is None for g in grads)
                    logging.info("grad debug: %d/%d gradients are None",
                                 n_none, len(grads))

                self.optimizer.apply_gradients(
                    zip(grads, self.model.trainable_variables)
                )
                loss_sum[ts_name] += float(loss)

            # Bookkeeping: compute mean MAE per set
            mean_mae_per_set = {
                ts: loss_sum[ts] / self.group_size[ts]
                for ts in loss_sum
            }
            total_react = sum(self.group_size[ts] for ts in loss_sum)
            mean_mae_per_set["MAE_total"] = sum(loss_sum.values()) / total_react
            self.model.MAE_train = mean_mae_per_set  # make visible to callbacks

            self._log_epoch(epoch, loss_sum)

            # Old-style callbacks
            self.metric_cb.on_epoch_end(epoch, logs=None)
            self.save_cb.on_epoch_end(epoch, logs=None)

            if epoch == 2 or epoch % 200 == 0:
                self._save_checkpoint(epoch, checkpoint_dir)

        # Final TurboMole weights dump
        self.dump_branch_weights(
            self.model,
            base=str(checkpoint_dir / "final_weights"),
            epoch_num="final",
        )

    # ──────────────────────────────────────────────────────────
    @staticmethod
    def dump_branch_weights(model, base: str, epoch_num: int):
        """
        Export NN weights in TurboMole-style format.

        Writes two single-column CSV files:

            {base}_exx_{epoch_num}
            {base}_mp2_{epoch_num}

        Rules:
        * Hidden layers duplicated into both files
        * Final Dense(2) split row-0 → EXX, row-1 → MP2
        """
        rows_exx, rows_mp2 = [], []

        for layer in model.layers:
            Wb = layer.get_weights()
            if len(Wb) != 2:   # skip Input, DFTLayer, etc.
                continue
            W, b = Wb

            if b.shape[0] > 2:  # hidden layer
                for col in W.T:
                    rows_exx.append(col); rows_mp2.append(col)
                rows_exx.append(b); rows_mp2.append(b)
            else:  # final layer (out=2)
                Wt = W.T
                rows_exx.append(Wt[0]); rows_mp2.append(Wt[1])
                rows_exx.append(np.array([b[0]]))
                rows_mp2.append(np.array([b[1]]))

        for tag, rows in (('_exx_', rows_exx), ('_mp2_', rows_mp2)):
            fname = f"{base}{tag}{epoch_num}"
            with open(fname, 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                for r in rows:
                    for v in r:
                        w.writerow([f"{v:24.17E}"])

    # ──────────────────────────────────────────────────────────
    def _log_epoch(self, epoch: int, loss_sum: Dict[str, float]):
        """Print per-testset MAEs and global WTMAD-2."""
        log_parts = []
        wtmad_2 = 0.0
        for name in self.testset_names:
            avg_mae = loss_sum[name] / self.group_size[name]
            if name not in ('W417', 'BH76_full', 'FracP'):  # exclude from WTMAD-2
                wtmad_2 += avg_mae * self.scale[name] / 100
            log_parts.append(f"{name}: {avg_mae:7.3f} kcal/mol")

        ram = self.process.memory_info().rss / 1024**2
        print(f"Epoch {epoch:3d}/{self.epochs} | RAM {ram:7.1f} MB | "
              + " | ".join(log_parts))
        print(f"WTMAD-2 {wtmad_2:7.1f} kcal/mol")

    def _save_checkpoint(self, epoch: int, checkpoint_dir: Path):
        """Dump branch weights every N epochs."""
        self.dump_branch_weights(
            self.model,
            base=str(checkpoint_dir / "weights_epoch"),
            epoch_num=epoch
        )
        print(f" ↳ wrote weights_epoch_exx_{epoch}  weights_epoch_mp2_{epoch}")

