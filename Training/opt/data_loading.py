"""
All I/O: reading grid points, assembling reaction objects,
and injecting D4 dispersion energies.
"""
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np
import tensorflow as tf

from auxiliary_functions import _read_molecule, _pad_to_15, extract_mols
from dispersion import inject_dispersion_energies

# ----------------------------------------------------------------------
# Reaction type alias:
# Each reaction is represented as a tuple of:
# (testset name, reaction key, reaction expression, reference value, dispersion dict)
# ----------------------------------------------------------------------
Reaction = Tuple[str, str, str, tf.Tensor, Dict]


def make_feature_matrices(x_train_full: np.ndarray, features) -> Tuple[np.ndarray, np.ndarray]:
    """
    Convert raw 28×N feature matrix into the two model inputs expected by the NN:
      - x_main: (2N, n_feat)  → the selected feature blocks for training
      - x_feat: (2N, 15)      → full padded feature set for auxiliary inputs

    Parameters
    ----------
    x_train_full : np.ndarray
        The raw 28×N grid feature matrix read from molecule files.
    features : list of bool
        Mask that indicates which feature blocks to keep.

    Returns
    -------
    x_main : np.ndarray
        Main input matrix for the NN with only selected features.
    x_feat : np.ndarray
        Auxiliary input matrix with always 15 features.
    """
    from auxiliary_functions import _unstack_array, build_feature_matrices

    # Split the full array into the physically meaningful quantities
    (ra, rb,
     gaa, gbb, gab,
     ta, tb,
     la, lb,
     easr, ebsr,
     exx_a, exx_b,
     mp2_opp, mp2_par) = (_unstack_array(x_train_full, axis=1))

    # Note: below are old formulas for gaa, gbb, gab in terms of gradients (kept for reference)
    # gaa = gax * gax + gay * gay + gaz * gaz
    # gab = gax * gbx + gay * gby + gaz * gbz
    # gbb = gbx * gbx + gby * gby + gbz * gbz

    # Build feature "blocks": each tuple will be concatenated in ab/ba order
    blocks = [
        (ra, rb),            # radial terms
        (gaa, gab, gbb),     # gradient scalar products
        (exx_a, exx_b),      # HF exchange densities
        (ta, tb),            # kinetic energy densities
        (la, lb),            # laplacians
        (easr, ebsr),        # short-range energies
        (mp2_opp,),          # opposite-spin MP2 contribution
        (mp2_par,)           # parallel-spin MP2 contribution
    ]

    # Build alpha-beta and beta-alpha stacked features for training
    ab_ba = build_feature_matrices(blocks, features)
    x_main = ab_ba.T                              # (2N, n_feat)

    # Always build full 15-dim feature set for auxiliary input
    x_feat = build_feature_matrices(blocks, [True]*8).T  # (2N, 15)
    return x_main, x_feat


def build_reaction_list(testset_objects: Dict, a1, a2, TESTSET_NAMES) -> List[Reaction]:
    """
    Construct the full flat reaction list used for training and evaluation.

    Parameters
    ----------
    testset_objects : Dict
        Mapping from testset name → testset object containing molecules, energies, etc.
    a1, a2 : float
        Dispersion scaling parameters for D4.
    TESTSET_NAMES : list of str
        Ordered list of testset names to include.

    Returns
    -------
    reactions : list of Reaction
        Flat list with one entry per reaction in all selected testsets.
    """
    reactions: List[Reaction] = []
    for ts_name in TESTSET_NAMES:
        ts = testset_objects[ts_name]

        # Inject D4 dispersion corrections into this testset (done in-place)
        inject_dispersion_energies(ts, ts_name, a1, a2,
                                   atoms=(ts_name == 'FracP'))

        # Iterate over all reactions defined in this testset
        for key, expr in ts.testset_calculations.items():
            reactions.append(
                (
                    ts_name,                          # testset identifier
                    key,                              # reaction key (e.g. "rxn1")
                    expr,                             # symbolic reaction expression
                    tf.constant(ts.exp_values[key],   # reference energy value (float32 tensor)
                                dtype=tf.float32),
                    ts.dispersion_energy_results      # dict of D4 dispersion results
                )
            )
    return reactions


def read_grid_points_for_molecule(ts_name: str, molecule: str, TESTSET_PATHS):
    """
    Read all grid-point features for a single molecule.

    Parameters
    ----------
    ts_name : str
        Name of the testset containing the molecule.
    molecule : str
        Molecule identifier.
    TESTSET_PATHS : dict
        Mapping from testset name → filesystem path.

    Returns
    -------
    e1e : np.ndarray
        One-electron energies.
    feat : np.ndarray
        Feature matrix padded to 15 columns (for consistency).
    w : np.ndarray
        Grid weights.
    """
    # Load molecule data from disk using the helper
    e1e, feat, w = _read_molecule(
        path=TESTSET_PATHS[ts_name],
        molecule=molecule,
    )

    # Pad the feature matrix so it always has 15 columns
    feat = _pad_to_15(feat)
    return e1e, feat, w
