#!/usr/bin/env python
# custom_callbacks.py
#
# Keras callbacks for logging metrics and exporting model weights
# in line-per-value (TurboMole‑style) format for downstream tools.
#
# Maintainer: Nora Kovacs <kovacs@tu-berlin.de>
# Project: Local (Doubly Local) Double Hybrids — training pipeline
#
# What’s inside
# -------------
# • PrintMeanPredictionCallback:
#     Writes the model’s custom per‑epoch metrics dictionary
#     (expected at model.MAE_train) to a text file.
#
# • CustomSaveCallback:
#     Every N epochs, exports the network weights as two separate files
#     for EXX and MP2 branches (one float per line). Hidden layers are
#     duplicated to both branches; the final Dense(out_dim=2) layer is
#     split row‑wise into EXX / MP2.
#
# Notes
# -----
# • We sort metric keys for deterministic logs.
# • If a model exposes only one output neuron at the end (out_dim==1),
#   we still write an EXX file and *also* mirror it into MP2 for
#   compatibility, with a warning.

from __future__ import annotations

import os
import csv
import sys
from typing import Dict, Any, Iterable, List

import numpy as np
import tensorflow as tf


class PrintMeanPredictionCallback(tf.keras.callbacks.Callback):
    """
    Write custom metrics stored in `model.MAE_train` to a text file each epoch.

    Expected model attribute
    ------------------------
    model.MAE_train : Dict[str, Union[tf.Tensor, np.ndarray, float]]
        A dictionary of scalar metrics to log. Values may be tensors or numbers.

    Parameters
    ----------
    filename : str
        Output file path. Appends one epoch block per call.
    """

    def __init__(self, filename: str = 'training_metrics.txt'):
        super().__init__()
        self.filename = filename

    def on_epoch_end(self, epoch: int, logs=None):
        # Try to fetch the metrics dict; fall back to empty dict
        metrics_dict: Dict[str, Any] = getattr(self.model, 'MAE_train', {}) or {}

        # Normalize values → numpy scalars
        metrics_numpy: Dict[str, float] = {}
        for key, value in metrics_dict.items():
            try:
                # tf.Tensor or tf.Variable
                metrics_numpy[key] = float(tf.keras.backend.get_value(value))
            except Exception:
                try:
                    metrics_numpy[key] = float(np.asarray(value))
                except Exception:
                    # If a value resists conversion, skip with a note
                    metrics_numpy[key] = float('nan')

        # Deterministic ordering for readability
        ordered_keys = sorted(metrics_numpy.keys())

        # Compose message
        msg_lines = [f"Epoch {epoch} | Training Metrics:"]
        for key in ordered_keys:
            val = metrics_numpy[key]
            msg_lines.append(f"  {key}: {val}")
        msg = "\n".join(msg_lines) + "\n"

        # Append to file
        with open(self.filename, 'a', encoding='utf-8') as f:
            f.write(msg)


class CustomSaveCallback(tf.keras.callbacks.Callback):
    """
    Export network weights in a TurboMole‑style single‑column format.

    Every `save_frequency` epochs (1‑based epoch count), two files are written:
      {base_output_path}_exx_{epoch_num}
      {base_output_path}_mp2_{epoch_num}

    • Hidden layers (out_dim > 2): weights/biases are duplicated to both branches.
    • Final layer:
        - If out_dim == 2 → row 0 → EXX, row 1 → MP2 (with biases split likewise)
        - If out_dim == 1 → duplicated to both files (with a warning)
        - If out_dim  < 1 → ignored

    Parameters
    ----------
    base_output_path : str
        Prefix for output filenames.
    save_frequency : int
        Save every N epochs (epoch numbers are 1‑based).
    also_save_at_end : bool
        Additionally save at training end (using the last epoch number).
    """

    def __init__(
        self,
        base_output_path: str = "weights_epoch",
        save_frequency: int = 200,
        also_save_at_end: bool = True,
    ):
        super().__init__()
        self.base_output_path = base_output_path
        self.save_frequency = max(int(save_frequency), 1)
        self.also_save_at_end = bool(also_save_at_end)
        self._last_epoch_seen = 0  # track for end-of-training save

    # ----------------------- Keras hooks -----------------------

    def on_epoch_end(self, epoch: int, logs=None):
        self._last_epoch_seen = epoch
        epoch_num = epoch + 1  # human‑friendly 1‑based counting
        if (epoch_num % self.save_frequency) == 0:
            self._save_weights_turbomole(epoch_num)

    def on_train_end(self, logs=None):
        if self.also_save_at_end:
            epoch_num = self._last_epoch_seen + 1
            self._save_weights_turbomole(epoch_num)

    # ----------------------- internals -------------------------

    def _save_weights_turbomole(self, epoch_num: int):
        """
        Extract weights and biases from each Dense layer and serialize them
        as two single‑column files (EXX & MP2), one float per line.
        """
        exx_rows: List[np.ndarray] = []
        mp2_rows: List[np.ndarray] = []

        # Iterate layers in model order for deterministic output
        for layer in self.model.layers:
            # Only Dense layers have (W, b) in the expected form
            weights = layer.get_weights()
            if len(weights) != 2:
                continue

            W, b = weights  # W: (in_dim, out_dim), b: (out_dim,)
            # Be robust to unexpected shapes
            if W.ndim != 2 or b.ndim != 1 or W.shape[1] != b.shape[0]:
                continue

            out_dim = int(b.shape[0])

            if out_dim > 2:
                # Hidden layers → duplicate columns and bias vector to both branches
                for col in W.T:         # iterate over output neurons
                    exx_rows.append(col)
                    mp2_rows.append(col)
                exx_rows.append(b)
                mp2_rows.append(b)

            elif out_dim == 2:
                # Final 2‑neuron head → split into EXX / MP2
                Wt = W.T  # (2, in_dim)
                exx_rows.append(Wt[0])
                mp2_rows.append(Wt[1])
                exx_rows.append(np.array([b[0]]))
                mp2_rows.append(np.array([b[1]]))

            elif out_dim == 1:
                # Single‑neuron head → mirror to both files (warn once)
                # This keeps downstream tools working even with 1‑output models.
                sys.stderr.write(
                    "[CustomSaveCallback] WARNING: final Dense has out_dim=1; "
                    "duplicating weights to EXX and MP2 outputs.\n"
                )
                exx_rows.append(W.ravel())
                mp2_rows.append(W.ravel())
                exx_rows.append(np.array([b[0]]))
                mp2_rows.append(np.array([b[0]]))
            else:
                # out_dim == 0 (degenerate) — nothing to save
                continue

        # Serialize as single‑column text (one float per line)
        fname_exx = f"{self.base_output_path}_exx_{epoch_num}"
        fname_mp2 = f"{self.base_output_path}_mp2_{epoch_num}"

        self._write_single_column(fname_exx, exx_rows)
        self._write_single_column(fname_mp2, mp2_rows)

    @staticmethod
    def _write_single_column(filename: str, rows: Iterable[np.ndarray]) -> None:
        """
        Write a list of 1D arrays to `filename`, one float per line,
        with a fixed scientific format (24.17E).
        """
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for row in rows:
                # Ensure 1D iteration
                flat = np.ravel(row)
                for val in flat:
                    writer.writerow([f"{float(val):24.17E}"])
