"""
Injects D4 dispersion energies into a given test-set object,
if it implements the expected interface.

This function provides a uniform way to add dispersion energies
to different benchmark test sets (e.g., SLIM20, SLIM16, W417, BH76),
as long as they define a method called `calculate_dispersion_energies()`.
"""

def inject_dispersion_energies(testset, name, a1, a2, atoms):
    """
    Compute and attach D4 dispersion energies to a test set in-place.

    Parameters
    ----------
    testset : object
        Test set instance expected to have a method `calculate_dispersion_energies`.
    name : str
        Name of the test set (for logging and bookkeeping).
    a1, a2 : float
        D4 damping function parameters.
    atoms : bool
        Whether to compute atomic reference dispersion energies (e.g., for FracP).

    Notes
    -----
    - If the test set object does not define the required method,
      the function simply logs a message and skips the operation.
    """
    # Check if the test set implements the expected interface
    if hasattr(testset, "calculate_dispersion_energies"):
        # Call the dispersion routine directly
        testset.calculate_dispersion_energies(name, a1, a2, atoms)
    else:
        # Gracefully skip and log a message for missing method
        print(f"[info] {name}: skipping dispersion (method missing)")
