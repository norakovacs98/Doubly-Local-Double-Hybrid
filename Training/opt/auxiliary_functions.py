#!/usr/bin/env python
# data_io.py
#
# Data loading & preprocessing helpers for training Local (Doubly Local) Double Hybrids.
#
# What this module does
# ---------------------
# • Load per-molecule grid artifacts produced in orbital_generation/ (NumPy .npy files)
#   - energies.npy            → pick column #2 (E_tot_minus_E_xc) as scalar e_1e by convention
#   - density_spin.npy        → [ρa, ρb, gaa, gbb, gab, τa, τb] per grid point
#   - density_exx_mp2.npy     → [exx_a, exx_b, mp2_opp, mp2_par] per grid point
#   - grid_weights.npy        → quadrature weights (one column)
# • Concatenate features into the canonical 11-row layout (transposed: rows = features).
# • Provide an optional zero-padding helper to map 11 → 15 features to stay compatible
#   with older pipelines that expect the 15-row layout.
# • Provide small utilities for AB/BA feature stacking and molecule list extraction.
#
# Maintainer: Nora Kovacs <kovacs@tu-berlin.de>
# Original snippets: project utilities; refined & documented here for GitHub.
#
# Conventions
# -----------
# Feature order (11-row layout):
#   0: ρa, 1: ρb, 2: gaa, 3: gbb, 4: gab, 5: τa, 6: τb, 7: exx_a, 8: exx_b, 9: mp2_opp, 10: mp2_par
#
# Canonical 15-row layout (legacy):
#   [ρa, ρb, gaa, gbb, gab, τa, τb, la, lb, easr, ebsr, exx_a, exx_b, mp2_opp, mp2_par]
# where {la, lb, easr, ebsr} are not used in the new pipeline → padded with zeros if needed.
#
# NOTE: All .npy arrays are expected to be float32 or float64; we cast to float32 for TF.
#       Shapes are validated and informative errors are raised early.

from __future__ import annotations

import os
import re
import csv
import pathlib
from typing import List, Tuple

import numpy as np
import tensorflow as tf  # imported here if downstream callers rely on tf dtypes

# Optional: a tiny debug dataset helper, kept import-safe
try:
    from debugtest import debugtest  # noqa: F401
except Exception:
    debugtest = None  # not mandatory


# ---------------------------------------------------------------------
# 0. Small utilities
# ---------------------------------------------------------------------
def _ensure_npy_exists(path: pathlib.Path, label: str) -> None:
    """Raise a clear error if a required .npy file is missing."""
    if not path.is_file():
        raise FileNotFoundError(f"Expected {label} at '{path}', but file was not found.")


def _to_float32(a: np.ndarray) -> np.ndarray:
    """Cast to np.float32 (no-op if already float32)."""
    if a.dtype != np.float32:
        return a.astype(np.float32, copy=False)
    return a


# ---------------------------------------------------------------------
# 1. Optional padding: 11-row → 15-row legacy layout
# ---------------------------------------------------------------------
def _pad_to_15(feat: np.ndarray) -> np.ndarray:
    """
    Map the new 11-row layout to the legacy 15-row layout by inserting 4 zero rows
    (la, lb, easr, ebsr) **after τb**.

    Parameters
    ----------
    feat : np.ndarray
        Shape (11, Ngrid) expected; returns (15, Ngrid).
        If feat is already 15 rows, it is returned unchanged.

    Returns
    -------
    np.ndarray
        Padded (or original) feature matrix with 15 rows.
    """
    if feat.ndim != 2:
        raise ValueError(f"_pad_to_15 expects a 2D array, got shape {feat.shape}.")
    if feat.shape[0] == 15:
        return feat
    if feat.shape[0] != 11:
        raise ValueError(f"_pad_to_15 expects 11 or 15 rows, got {feat.shape[0]} rows.")
    zeros = np.zeros((4, feat.shape[1]), dtype=feat.dtype)
    # rows 0..6 are up to τb, rows 7..10 become zeros, and 11..14 keep EXX+MP2
    return np.vstack((feat[:7], zeros, feat[7:]))


def _unstack_array(a: np.ndarray, axis: int) -> np.ndarray:
    """
    Move `axis` to the front (alias for np.moveaxis) to get
    a 'stack of arrays' view when that’s convenient downstream.
    """
    return np.moveaxis(a, axis, 0)


# ---------------------------------------------------------------------
# 2. IO: read a single molecule folder
# ---------------------------------------------------------------------
def _read_molecule(path: str | os.PathLike[str], molecule: str
                   ) -> Tuple[np.floating, np.ndarray, np.ndarray]:
    """
    Read grid data for a single molecule from `{path}/{molecule}/`.

    Required files in the directory:
      - energies.npy            : 1D or 2D array. We take column #2 by convention.
      - density_spin.npy        : shape (Ngrid, 7)   → [ρa, ρb, gaa, gbb, gab, τa, τb]
      - density_exx_mp2.npy     : shape (Ngrid, 4)   → [exx_a, exx_b, mp2_opp, mp2_par]
      - grid_weights.npy        : shape (Ngrid,)     → quadrature weights

    Returns
    -------
    e_1e : float32
        Scalar energy-like quantity extracted from `energies.npy` (column #2).
    features : np.ndarray
        Feature matrix with shape (11, Ngrid): the 11-row canonical layout.
    weights : np.ndarray
        Quadrature weights with shape (Ngrid,).

    Raises
    ------
    FileNotFoundError, ValueError
        If required files are missing or shapes are inconsistent.
    """
    base = pathlib.Path(path) / molecule

    # --- energies.npy → pick column #2 (index 2) by convention -----------
    energies_path = base / "energies.npy"
    _ensure_npy_exists(energies_path, "energies.npy")
    energies = _to_float32(np.load(energies_path))

    if energies.ndim == 1:
        if energies.size < 3:
            raise ValueError(f"{energies_path} has < 3 elements – cannot pick column #2.")
        e_1e = energies[2]
    else:
        if energies.shape[1] < 3:
            raise ValueError(f"{energies_path} has fewer than 3 columns.")
        e_1e = energies[0, 2]

    # --- density_spin.npy (Ngrid, 7) -------------------------------------
    dspin_path = base / "density_spin.npy"
    _ensure_npy_exists(dspin_path, "density_spin.npy")
    feat1 = _to_float32(np.load(dspin_path))
    if feat1.ndim != 2 or feat1.shape[1] < 7:
        raise ValueError(f"{dspin_path} expects shape (N,7), got {feat1.shape}.")

    # --- density_exx_mp2.npy (Ngrid, 4) ----------------------------------
    dexmp2_path = base / "density_exx_mp2.npy"
    _ensure_npy_exists(dexmp2_path, "density_exx_mp2.npy")
    feat2 = _to_float32(np.load(dexmp2_path))
    if feat2.ndim != 2 or feat2.shape[1] < 4:
        raise ValueError(f"{dexmp2_path} expects shape (N,4), got {feat2.shape}.")

    # --- grid_weights.npy (Ngrid,) ---------------------------------------
    weights_path = base / "grid_weights.npy"
    _ensure_npy_exists(weights_path, "grid_weights.npy")
    weights = _to_float32(np.load(weights_path))
    if weights.ndim != 1:
        raise ValueError(f"{weights_path} expects 1D shape (N,), got {weights.shape}.")

    # Sanity: all Ngrid must match
    n1, n2, nw = feat1.shape[0], feat2.shape[0], weights.shape[0]
    if not (n1 == n2 == nw):
        raise ValueError(f"Grid length mismatch: spin={n1}, exx_mp2={n2}, weights={nw} at '{base}'.")

    # Concatenate to canonical 11-column (per grid point), then transpose (rows=features)
    # Order: ρa, ρb, gaa, gbb, gab, τa, τb, exx_a, exx_b, mp2_opp, mp2_par
    features = np.hstack((feat1[:, [0, 1, 2, 3, 4, 5, 6]], feat2))  # (Ngrid, 11)
    features = features.T  # (11, Ngrid)

    return np.float32(e_1e), features, weights


# ---------------------------------------------------------------------
# 3. Feature matrix builders (AB/BA stacking)
# ---------------------------------------------------------------------
def build_feature_matrices(blocks, logical_mask):
    """
    Build αβ and βα stacked feature arrays from iterable of blocks.

    Parameters
    ----------
    blocks : Iterable[Tuple[np.ndarray, ...]]
        Each entry is a tuple/list containing feature arrays for a block.
    logical_mask : Iterable[bool]
        If True at index i, include blocks[i].

    Returns
    -------
    np.ndarray
        Concatenated array with αβ followed by βα along the last axis.
    """
    ab_list, ba_list = [], []
    for idx, block in enumerate(blocks):
        if logical_mask[idx]:
            ab_list.extend(block)       # αβ as listed
            ba_list.extend(block[::-1]) # βα (reverse order)
    ab_array = np.array(ab_list)
    ba_array = np.array(ba_list)
    return np.concatenate((ab_array, ba_array), axis=1)


# ---------------------------------------------------------------------
# 4. Tiny regex helpers shared across modules
# ---------------------------------------------------------------------
_EXTRACT_RE = re.compile(r"\['([^']+)'\]")

def extract_mols(expr: str) -> List[str]:
    """
    Return ordered, de-duplicated list of molecule names matched by the regex
    pattern in `expr`. The pattern targets strings like "['MOL']".

    Example
    -------
    >>> extract_mols("... ['H2O'] ... ['NH3'] ... ['H2O'] ...")
    ['H2O', 'NH3']
    """
    seen, order = set(), []
    for m in _EXTRACT_RE.findall(expr):
        if m not in seen:
            seen.add(m)
            order.append(m)
    return order
