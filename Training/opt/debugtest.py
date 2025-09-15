from testsetclass import TestsetClass
class debugtest(TestsetClass):
    """
    A class to store molecular data and corresponding calculations for debugging and testing purposes.

    Attributes
    ----------
    molecules : list[str]
        List of molecule identifiers used in test calculations.

    exp_values : dict[str, float]
        Dictionary mapping test identifiers to their expected (experimental) values.

    testset_calculations : dict[str, str]
        Dictionary describing molecular calculations in symbolic format, 
        defining the reaction or calculation for each test identifier.

    """

    def __init__(self):
        super().__init__()
        self.molecules = [
            'b2', 'b'
        ]

        self.exp_values = {
            '133': 67.459,
        }

        self.testset_calculations = {
            '133': "-1 * ['b2'] + 2 * ['b']",
        }

        self.charges = {'b2': 0.0, 'b': 0.0}
