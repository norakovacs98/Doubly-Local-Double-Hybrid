#!/usr/bin/env python
# train.py
#
# High-level training driver for Doubly Local Double Hybrid LMFs.
#
# - Loads test sets (paths configurable; no hard-coded cluster paths)
# - Builds a NN with ModelCreator
# - Trains via Trainer with per-testset scaling
#
# Maintainer: Nora Kovacs <kovacs@tu-berlin.de>
#
# Notes:
# • Keep repository- and machine-specific paths OUT of the script.
# • Use environment variables or a small config file for paths.
# • See “CONFIGURATION” section below for options.

import os
import sys
sys.path.insert(0, './opt/')   # project-local modules (trainer, model_creator, etc.)

from pathlib import Path
import argparse
import logging

from tensorflow import keras as K
from trainer import Trainer
from testset_factory import instantiate as instantiate_testsets
from model_creator import ModelCreator

# =====================================================================
# CONFIGURATION
# =====================================================================
# You can configure dataset locations in three ways (priority order):
#
# 1) Environment variable DATA_ROOT (recommended)
#    Example:
#       export DATA_ROOT=/data/density_jobs
#    then each testset path is resolved as: ${DATA_ROOT}/{TESTSET}
#
# 2) A simple mapping dict below (TESTSET_PATHS), with placeholders.
#
# 3) Command-line --debug flag uses a tiny “debugtest” to sanity check.
#
# Per-testset SCALE values are kept here. Adjust freely.

# Default per-testset scaling (used in the training loss weighting)
DEFAULT_SCALE = {
    'W417'     : 50.00,
    'BH76_full': 100.00,
    'ACONF'    : 464.35,
    'AHB21'    : 74.06,
    'ALKBDE10' : 1.88,
    'AMINO20x4': 9906.21,
    'BH76'     : 167.46,
    'BHPERI'   : 40.78,
    'BSR36'    : 302.14,
    'BUT14DIOL': 1381.21,
    'CDIE20'   : 124.03,
    'FH51'     : 63.36,
    'G21EA'    : 70.21,
    'G21IP'    : 4.75,
    'G2RC'     : 15.35,
    'HAL59'    : 7.285,
    'HEAVY28'  : 1.56,
    'ICONF'    : 333.79,
    'IL16'     : 1.77,
    'INV24'    : 68.30,
    'ISO34'    : 149.83,
    'MB1643'   : 5.61,
    'PA26'     : 13.50,
    'PArel'    : 326.28,
    'PNICO23'  : 116.97,
    'PX13'     : 19.13,
    'RSE43'    : 114.86,
    'S22'      : 250.40,
    'S66'      : 751.90,
    'SIE4x4'   : 28.67,
    'TAUT15'   : 278.61,
    'W411'     : 26.80,
    'WATER27'  : 3.77,
    'WCPT18'   : 30.0,
    'YBDE18'   : 5.52,
}

# Canonical list of training testsets (customize as you like)
DEFAULT_TESTSET_NAMES = [
    'W417', 'BH76_full', 'ACONF', 'AHB21', 'ALKBDE10', 'AMINO20x4', 'BH76',
    'BHPERI', 'BSR36', 'BUT14DIOL', 'CDIE20', 'FH51', 'G21EA', 'G21IP', 'G2RC',
    'HAL59', 'HEAVY28', 'ICONF', 'IL16', 'INV24', 'ISO34', 'MB1643', 'PA26',
    'PArel', 'PNICO23', 'PX13', 'RSE43', 'S22', 'S66', 'SIE4x4', 'TAUT15',
    'W411', 'WATER27', 'WCPT18', 'YBDE18'
]

# If DATA_ROOT is set, we construct paths automatically.
# Otherwise, we leave clear placeholders to be filled by the user.
DATA_ROOT = os.environ.get("DATA_ROOT", "").rstrip("/")

def build_paths(names):
    """Create a {testset: path} dict either from DATA_ROOT or placeholders."""
    if DATA_ROOT:
        return {name: f"{DATA_ROOT}/{name}" for name in names}
    # Fallback: explicit placeholders (kept readable for quick editing)
    return {name: f"/path/to/density_jobs/{name}" for name in names}


# =====================================================================
# CLI
# =====================================================================
parser = argparse.ArgumentParser(description="Training script for Local Hybrid LMFs")
parser.add_argument("--debug", action="store_true",
                    help="train only on the lightweight 'debugtest' set")
parser.add_argument("--epochs", type=int, default=3000, help="number of epochs")
parser.add_argument("--lr", type=float, default=1e-3, help="learning rate")
parser.add_argument("--restart", type=str, default="old.weights.h5",
                    help="optional restart weights file (HDF5)")
parser.add_argument("--seed", type=int, default=42, help="random seed")
parser.add_argument("--log", type=str, default="training_metrics.txt",
                    help="training log file")
CLI = parser.parse_args()


# =====================================================================
# LOGGING
# =====================================================================
log_path = Path(CLI.log)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    handlers=[logging.FileHandler(log_path, mode="w"),
              logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


# =====================================================================
# MAIN
# =====================================================================
def main() -> None:
    # --------------------------------------------------------------
    # DATASETS & SCALING
    # --------------------------------------------------------------
    if CLI.debug:
        # Ultra-light run for sanity checking the pipeline end-to-end
        TESTSET_NAMES = ["debugtest"]
        TESTSET_PATHS = {"debugtest": os.environ.get("DEBUGTEST_ROOT", "/path/to/debugtest")}
        SCALE         = {"debugtest": 1.0}
        logger.info("DEBUG mode: using 'debugtest' only.")
    else:
        TESTSET_NAMES = list(DEFAULT_TESTSET_NAMES)
        TESTSET_PATHS = build_paths(TESTSET_NAMES)
        SCALE         = dict(DEFAULT_SCALE)

    # Log the resolved paths (short summary)
    logger.info("Training on %d testsets.", len(TESTSET_NAMES))
    for name in TESTSET_NAMES[:8]:
        logger.info("  %s -> %s", name, TESTSET_PATHS.get(name, "N/A"))
    if len(TESTSET_NAMES) > 8:
        logger.info("  ... (%d more)", len(TESTSET_NAMES) - 8)

    # --------------------------------------------------------------
    # MODEL / TRAINING HYPERPARAMETERS
    # --------------------------------------------------------------
    # Feature flags (example layout; align with your data extraction):
    #   0: density (ρ), 1: gradient/|∇ρ|^2 or equivalent,
    #   2: EXX density, 3: kinetic energy density τ,
    #   4: Laplacian ∇²ρ, 5: short-range EXX, 6: MP2 OS, 7: MP2 SS
    FEATURES = [True, True, False, True, False, False, False, False]
    NUM_INPUTS = len(FEATURES)      # keep consistent automatically

    EPOCHS            = int(CLI.epochs)
    LEARNING_RATE     = float(CLI.lr)
    L2_RATIO          = 0.0
    HIDDEN_UNITS      = 128
    NUM_LAYERS        = 4
    ACTIVATION_HIDDEN = 'gelu'
    ACTIVATION_OUTPUT = 'sigmoid'

    # Input transforms / output scaling (match your DataLoader expectations)
    INPUT_SQUEEZE     = 'SignedLogTransform'   # e.g., log(1+|x|)*sign(x)
    LINEAR_SCALING    = 'm0p1'                 # map to [-1, 1] internally
    NEG_PUNISH        = 1000.0                 # penalize negative predictions if needed

    # Dispersion (D4) placeholders (if Trainer supports them)
    A1 = 0.0
    A2 = 0.0
    S6 = 0.0
    S8 = 0.0

    # XC model selections
    X_MODEL  = 'PBE'   # exchange backbone
    C_MODEL  = 'B95'   # correlation model (B95/B97 family supported)

    # Linear scaling for correlation (tuned elsewhere)
    SCAL_OPP = [1.2291]   # opposite-spin scale(s)
    SCAL_SS  = [0.8178]   # same-spin scale(s)

    # Nonlinear correlation params (example)
    C_SS     = 0.09544
    C_OPP    = 0.004987

    # Range separation & strong-correlation toggles (if available)
    RS_MODEL = False
    QAC_MODEL = ['none']  # e.g., ['pade'] or ['erf'] if implemented

    # Restart weights (optional). Leave file missing if training from scratch.
    RESTART_FILE = CLI.restart if CLI.restart else None

    # --------------------------------------------------------------
    # MODEL CREATION
    # --------------------------------------------------------------
    creator = ModelCreator(
        num_inputs                  = NUM_INPUTS,
        input_squeeze               = INPUT_SQUEEZE,
        number_of_layers            = NUM_LAYERS,
        hidden_units                = HIDDEN_UNITS,
        activation_function_hidden  = ACTIVATION_HIDDEN,
        activation_function_output  = ACTIVATION_OUTPUT,
        linear_scaling              = LINEAR_SCALING,
        l2_ratio                    = L2_RATIO,

        # XC model choices
        x_model                     = X_MODEL,
        c_model                     = C_MODEL,

        # Exchange fraction (nlx): 1.0 → always full PBEx as baseline
        nlx                         = 1.0,

        # Correlation scaling (B95/B97)
        scal_opp                    = SCAL_OPP,
        scal_ss                     = SCAL_SS,

        # Reproducibility
        seed                        = int(CLI.seed),

        # Nonlinear corr params
        c_ss                        = C_SS,
        c_opp                       = C_OPP,

        # If True, train correlation-only part (leave False for joint training)
        corr_train                  = False,

        # Extras (if supported)
        rs_model                    = RS_MODEL,
        qac                         = QAC_MODEL,

        # Warm start (if file exists)
        restart                     = RESTART_FILE
    )

    model = creator.create_model()
    optim = K.optimizers.Adam(learning_rate=LEARNING_RATE)

    # --------------------------------------------------------------
    # TRAINER
    # --------------------------------------------------------------
    trainer = Trainer(
        model            = model,
        optimizer        = optim,
        testset_objects  = instantiate_testsets(),  # factory builds parsers/loaders
        s6               = S6,
        s8               = S8,
        a1               = A1,
        a2               = A2,
        testset_names    = TESTSET_NAMES,
        testset_paths    = TESTSET_PATHS,
        scale            = SCALE,
        features         = FEATURES,
        neg_punish       = NEG_PUNISH,
        epochs           = EPOCHS,
        debug_print      = bool(CLI.debug),
    )

    # Kick off training (checkpoints written to current directory)
    trainer.train(checkpoint_dir=Path("."))


if __name__ == "__main__":
    main()
