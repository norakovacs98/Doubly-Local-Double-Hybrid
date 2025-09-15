# testsetclass.py
# -------------------------------------------------------------------- #
#  Lightweight base class for every Slim-20 dataset.                   #
#  Ensures that all test sets expose a consistent interface, so the    #
#  training/evaluation pipeline can treat them uniformly.              #
# -------------------------------------------------------------------- #
from __future__ import annotations

import random
from typing import Dict, Any


class TestsetClass:
    """
    Base class that guarantees the attributes and methods the pipeline expects.

    Attributes
    ----------
    dispersion_energy_results : Dict[str, float]
        Always defined. Holds D4 dispersion energies keyed by reaction ID.
        Populated either by real D4 calls or by the dummy stubs here.

    random_split : Dict[str, int]
        Optional mapping from reaction key → {0,1}, used for random train/test
        splitting. Values are integers: 1 = selected for training, 0 = hold-out.

    Methods
    -------
    assign_random_values(N=50, seed=42)
        Randomly select N% of reactions for training (flag=1), others = 0.

    run_dftd4(*args, **kwargs)
        Stub method. Returns zeroed dispersion coefficients (s6, s8, s9).

    calculate_dispersion_energies(*args, **kwargs)
        Stub method. Inserts a single dummy dispersion entry (0.0) so that
        the caller can continue without checking for missing dispersion.
    """

    # ----------------------------------------------------------------
    # constructor
    # ----------------------------------------------------------------
    def __init__(self) -> None:
        # Will be populated by dispersion calculation (real or dummy)
        self.dispersion_energy_results: Dict[str, float] = {}

        # Used when assigning random train/test splits
        self.random_split: Dict[str, int] = {}

    # ----------------------------------------------------------------
    # helper: assign random train/test flags
    # ----------------------------------------------------------------
    def assign_random_values(self, N: int = 50, seed: int = 42) -> None:
        """
        Randomly mark N% of the reaction keys in ``self.testset_calculations``
        with flag = 1 (train), the rest with 0 (test). Stores results in
        ``self.random_split``.

        Parameters
        ----------
        N : int, default=50
            Percentage of reactions to mark with 1.
        seed : int, default=42
            Random seed for reproducibility.
        """
        keys = list(self.testset_calculations.keys())
        random.seed(seed)

        selected = set(random.sample(keys, int(len(keys) * N / 100)))
        self.random_split = {k: int(k in selected) for k in keys}

    # ----------------------------------------------------------------
    # dispersion stubs – keep the pipeline working without D4 installed
    # ----------------------------------------------------------------
    def run_dftd4(self, *_: Any, **__: Any) -> Dict[str, float]:
        """
        Dummy D4 call – always returns zero dispersion coefficients.
        Exists so the pipeline can call ``.run_dftd4()`` unconditionally.
        """
        return {"s6": 0.0, "s8": 0.0, "s9": 0.0}

    def calculate_dispersion_energies(self, *_: Any, **__: Any) -> float:
        """
        Dummy dispersion calculation. Invoked by ``inject_dispersion_energies``.

        Behavior:
        - Inserts a new dummy entry into ``self.dispersion_energy_results``.
        - Returns 0.0 so the caller has a numeric result to continue with.

        This keeps the workflow functional even if no D4 library is available.
        """
        key = f"dummy_{len(self.dispersion_energy_results)}"
        self.dispersion_energy_results[key] = 0.0
        return 0.0
