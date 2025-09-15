from testsetclass import TestsetClass
# --- Begin ACONF.py ---
"""
    A class to store molecular data and corresponding calculations for the slim20 datasets.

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

class ACONF(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['H_ttt', 'H_g+x-t+']
        self.exp_values = {'10': 2.632}
        self.testset_calculations = {'10': "-1 * ['H_ttt'] +1 * ['H_g+x-t+']"}
        self.charges = {'H_ttt': 0.0, 'H_g+x-t+': -0.0}
    # --- End ACONF.py ---


# --- Begin AHB21.py ---


class AHB21(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['12A',  '2', '2B', '12', '12B', '2A']
        self.exp_values = {'1': -32.50, '11': -14.13, '12': -26.01, '13': -11.07, '14': -8.62, '15': -15.73, '16': -26.24, '17': -12.80, '18': -20.65, '19': -21.03, '20': -31.40}
        self.testset_calculations = {'1': "+1 * ['2'] -1 * ['2A'] -1 * ['2B']",
              '11': "+1 * ['12'] -1 * ['12A'] -1 * ['12B']"}
        self.charges = {'12A': -1.0,  '2': -1.0,  '2B': -0.0,  '12': -1.0, '12B': 0.0,'2A': -1.0}
    # --- End AHB21.py ---


# --- Begin ALKBDE10.py ---


class ALKBDE10(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['mg', 's', 'f', 'h', 'mgs', 'hf']
        self.exp_values = {'3': 142.1, '8': 56.7}
        self.testset_calculations = {
              '3': "-1 * ['hf'] +1 * ['h'] +1 * ['f']",
              '8': "-1 * ['mgs'] +1 * ['mg'] +1 * ['s']"}
        self.charges = {'mg': -0.0, 's': -0.0, 'f': -0.0, 'h': -0.0,  'mgs': -0.0, 'hf': 0.0}
    # --- End ALKBDE10.py ---

# --- Begin AMINO20x4.py ---


class AMINO20x4(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['GLY_xac', 'GLY_xab']
        self.exp_values = {'30': 2.743}
        self.testset_calculations = {'30': "-1 * ['GLY_xac'] +1 * ['GLY_xab']"}
        self.charges = {'GLY_xac': -0.0, 'GLY_xab': -0.0}
    # --- End AMINO20x4.py ---

# --- Begin BH76.py ---


class BH76(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['n2', 'hf2ts', 'RKT09', 'f', 'hn2ts',  'HS',  'f2', 'H2', 'f-',  'RKT16', 'H2O',  'hoch3fts',  'clch3clts', 'RKT02', 'n2ohts', 'ch3oh', 'C2H5', 'oh',  'hf', 'h',  'clch3clcomp']
        self.exp_values = {'1': 82.60, '8': 1.5,  '18': 13.5,  '25': 17.6,  '28': 14.6, '40': 5.2,  '53': 20.4,  '63': 17.2}
        self.testset_calculations = {'1': "-1 * ['oh'] -1 * ['n2'] +1 * ['n2ohts']",
              '8': "-1 * ['h'] -1 * ['f2'] +1 * ['hf2ts']",
              '18': "-1 * ['clch3clcomp'] +1 * ['clch3clts']",
              '25': "-1 * ['ch3oh'] -1 * ['f-'] +1 * ['hoch3fts']",
              '28': "-1 * ['h'] -1 * ['n2'] +1 * ['hn2ts']",
              '40': "-1 * ['oh'] -1 * ['H2'] +1 * ['RKT02']",
              '53': "-1 * ['H2O'] -1 * ['C2H5'] +1 * ['RKT09']",
              '63': "-1 * ['H2'] -1 * ['HS'] +1 * ['RKT16']"}
        self.charges = {'n2': 0.0, 'hf2ts': 0.0, 'RKT09': 0.0, 'f': -0.0, 'hn2ts': 0.0,  'HS': -0.0,  'f2': -0.0,  'H2': 0.0, 'f-': -1.0,  'RKT16': -0.0, 'H2O': 0.0, 'hoch3fts': -1.0,  'clch3clts': -1.0,  'RKT02': 0.0,  'n2ohts': -0.0,  'ch3oh': -0.0,  'C2H5': 0.0, 'oh': 0.0,  'hf': 0.0, 'h': -0.0,  'clch3clcomp': -1.0}
    # --- End BH76.py ---



# --- Begin BHDIV10.py ---


class BHDIV10(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['ts5',  'ed5']
        self.exp_values = {'4': 15.94}
        self.testset_calculations = {'4': "-1 * ['ed5'] +1 * ['ts5']"}
        self.charges = { 'ts5': -0.0, 'ed5': -0.0}
    # --- End BHDIV10.py ---

# --- Begin BHPERI.py ---


class BHPERI(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['1,3-Pentadiene', '1,3-Butadiene',  'Ethylene', '04r', 'TS7', '04ts', '00r', 'TS4']
        self.exp_values = { '3': 39.7,  '6': 22.3,  '21': 22.9, }
        self.testset_calculations = {'3': "-1 * ['1,3-Pentadiene'] +1 * ['TS4']",
              '6': "-1 * ['1,3-Butadiene'] -1 * ['Ethylene'] +1 * ['TS7']",
              '21': "-1 * ['04r'] -1 * ['00r'] +1 * ['04ts']"}
        self.charges = { '1,3-Pentadiene': 0.0, '1,3-Butadiene': 0.0, 'Ethylene': 0.0, '04r': 0.0,  'TS7': 0.0,   '04ts': 0.0,  '00r': 0.0,  'TS4': -0.0}
    # --- End BHPERI.py ---

# --- Begin BHROT27.py ---




# --- Begin BSR36.py ---


class BSR36(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = [ 'c2h6', 'h2', 'ch4']
        self.exp_values = { '1': 9.50}
        self.testset_calculations = { '1': "+5 * ['c2h6'] -1 * ['h2'] -4 * ['ch4']"}
        self.charges = {'c2h6': 0.0, 'h2': 0.0, 'ch4': 0.0}
    # --- End BSR36.py ---

# --- Begin BUT14DIOL.py ---


class BUT14DIOL(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['B16', 'B51', 'B22', 'B1', 'B30']
        self.exp_values = {'14': 2.23, '20': 2.74, '28': 2.85,'49': 3.37}
        self.testset_calculations = {
              '14': "-1 * ['B1'] +1 * ['B16']",
              '20': "-1 * ['B1'] +1 * ['B22']",
              '28': "-1 * ['B1'] +1 * ['B30']",
              '49': "-1 * ['B1'] +1 * ['B51']"}
        self.charges = {'B16': 0.0, 'B51': 0.0,'B22': -0.0, 'B1': -0.0, 'B30': -0.0}
    # --- End BUT14DIOL.py ---





class CDIE20(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['R25', 'R22', 'P40', 'R40', 'P25', 'P22', 'P20']
        self.exp_values = {'2': -5.9, '3': -4.8,  '7': 1.7, }
        self.testset_calculations = {'2': "-1 * ['R22'] +1 * ['P22']",
              '3': "-1 * ['R25'] +1 * ['P25']",
              '7': "-1 * ['R40'] +1 * ['P40']"}
        self.charges = {'R25': 0.0,  'R22': 0.0,  'P40': -0.0,  'R40': 0.0,  'P25': 0.0, 'P22': 0.0, 'P20': 0.0}
    # --- End CDIE20.py ---



class DIPCS10(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['h2s_2+','mg_2+','mg','h2s']
        self.exp_values = {'6': 733.0, '8': 522.1}
        self.testset_calculations = {'6': "-1 * ['h2s'] +1 * ['h2s_2+']",
              '8': "-1 * ['mg'] +1 * ['mg_2+']"}
        self.charges = {'h2s_2+': 2.0, 'mg_2+': 2.0, 'mg': -0.0, 'h2s': -0.0}
    # --- End DIPCS10.py ---

# --- Begin FH51.py ---


class FH51(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['NH3', 'C4H9ONO', 'HCl', 'H2O2', 'Cl2', 'cis-2-pentene', 'C4H9CHO','C2H5CClCHCH3', 'methylpyrrole','C4H9NO2', 'H2O', 'methylfuran', 'pentanol', 'trans-2-pentene']
        self.exp_values = {'6': -63.89, '19': -31.22, '34': -10.70, '41': -3.25, '46': -1.15}
        self.testset_calculations = {'6': "-1 * ['pentanol'] -1 * ['H2O2'] +1 * ['C4H9CHO'] +2 * ['H2O']",
              '19': "-1 * ['trans-2-pentene'] -1 * ['Cl2'] +1 * ['C2H5CClCHCH3'] +1 * ['HCl']",
              '34': "-1 * ['methylfuran'] -1 * ['NH3'] +1 * ['methylpyrrole'] +1 * ['H2O']",
              '41': "-1 * ['C4H9ONO'] +1 * ['C4H9NO2']",
              '46': "-1 * ['cis-2-pentene'] +1 * ['trans-2-pentene']"}
        self.charges = {'NH3': 0.0, 'C4H9ONO': 0.0, 'HCl': 0.0, 'H2O2': -0.0, 'Cl2': -0.0,'cis-2-pentene': 0.0, 'C4H9CHO': 0.0, 'C2H5CClCHCH3': 0.0, 'methylpyrrole': -0.0, 'C4H9NO2': -0.0, 'H2O': 0.0, 'methylfuran': 0.0, 'pentanol': 0.0,  'trans-2-pentene': 0.0, }
    # --- End FH51.py ---

# --- Begin G21EA.py ---


class G21EA(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['EA_16', 'EA_16n']
        self.exp_values = {'15': 31.4}
        self.testset_calculations = {'15': "+1 * ['EA_16n'] -1 * ['EA_16']",}
        self.charges = {'EA_16': -1.0,  'EA_16n': -0.0}
    # --- End G21EA.py ---

# --- Begin G21IP.py ---


class G21IP(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['IP_68','na','na+','f', 'IP_62', '137','f+', '13']
        self.exp_values = {'7': 401.7, '8': 118.5, '18': 292.648,'24': 239.300}
        self.testset_calculations = {'7': "+1 * ['f+'] -1 * ['f']",
              '8': "+1 * ['na+'] -1 * ['na']",
              '18': "+1 * ['IP_62'] -1 * ['13']",
              '24': "+1 * ['IP_68'] -1 * ['137']",}
        self.charges = {'IP_68': 1.0, 'na': 0.0, 'na+': 1.0, 'f': 0.0,'IP_62': 1.0, '137': -0.0, 'f+': 1.0, '13': 0.0}
    # --- End G21IP.py ---

# --- Begin G2RC.py ---


class G2RC(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['45', '51', '14', '94','39', '25', '1']
        self.exp_values = {'8': -27.30, '22': -135.40, '23': -154.04}
        self.testset_calculations = {'8': "-1 * ['39'] -1 * ['45'] +2 * ['51']",
              '22': "-1 * ['1'] -1 * ['39'] +2 * ['14']",
              '23': "-3 * ['25'] +1 * ['94']"}
        self.charges = {'45': -0.0, '51': 0.0, '14': 0.0, '94': -0.0, '39': 0.0,'25': 0.0, '1': 0.0}
    # --- End G2RC.py ---

# --- Begin HAL59.py ---


class HAL59(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['30_CF3I-benB',  'PCH', 'NCH_NIS', 'NCH_PhI', 'BrBr_PCH', '30_CF3I-benA','BrBr', '30_CF3I-benAB', 'NCH', 'NIS', 'BrBr_NCH', 'PhI']
        self.exp_values = { '7': 1.87,  '12': 1.18, '13': 3.61, '22': 5.91, '58': 3.91}
        self.testset_calculations = {'7': "-1 * ['NCH_PhI'] +1 * ['NCH'] +1 * ['PhI']",
              '12': "-1 * ['BrBr_PCH'] +1 * ['BrBr'] +1 * ['PCH']",
              '13': "-1 * ['BrBr_NCH'] +1 * ['BrBr'] +1 * ['NCH']",
              '22': "-1 * ['NCH_NIS'] +1 * ['NCH'] +1 * ['NIS']",
              '58': "+1 * ['30_CF3I-benA'] +1 * ['30_CF3I-benB'] -1 * ['30_CF3I-benAB']"}
        self.charges = {'30_CF3I-benB': -0.0,'PCH': -0.0, 'NCH_NIS': -0.0, 'NCH_PhI': -0.0,'BrBr_PCH': -0.0, '30_CF3I-benA': 0.0, 'BrBr': 0.0, '30_CF3I-benAB': -0.0, 'NCH': -0.0, 'NIS': -0.0, 'BrBr_NCH': 0.0,'PhI': 0.0}
    # --- End HAL59.py ---

# --- Begin HEAVY28.py ---


class HEAVY28(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['sbh3', 'bih3_h2s','h2s','sbh3_2', 'bih3']
        self.exp_values = { '2': 1.36,  '14': 1.28}
        self.testset_calculations = {'2': "-1 * ['bih3_h2s'] +1 * ['bih3'] +1 * ['h2s']",
              '14': "-1 * ['sbh3_2'] +2 * ['sbh3']"}
        self.charges = { 'sbh3': 0.0, 'bih3_h2s': 0.0, 'h2s': -0.0, 'sbh3_2': -0.0, 'bih3': 0.0}
    # --- End HEAVY28.py ---



# --- Begin ICONF.py ---


class ICONF(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = [ 'S4O4_1',  'S4O4_2']
        self.exp_values = {'10': 4.39}
        self.testset_calculations = {'10': "-1 * ['S4O4_1'] +1 * ['S4O4_2']"}
        self.charges = {'S4O4_1': -0.0,  'S4O4_2': -0.00}
    # --- End ICONF.py ---



# --- Begin IL16.py ---


class IL16(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['227B', '227', '213B', '152B', '231B', '144B', '144',  '227A', '152', '152A', '213A',  '213',  '231', '231A','144A']
        self.exp_values = {'1': -120.80, '5': -87.42, '9': -112.75,  '11': -118.19,  '15': -102.37}
        self.testset_calculations = {'1': "+1 * ['144'] -1 * ['144A'] -1 * ['144B']",
              '5': "+1 * ['152'] -1 * ['152A'] -1 * ['152B']",
              '9': "+1 * ['213'] -1 * ['213A'] -1 * ['213B']",
              '11': "+1 * ['227'] -1 * ['227A'] -1 * ['227B']",
              '15': "+1 * ['231'] -1 * ['231A'] -1 * ['231B']"}
        self.charges = {'227B': -1.0,  '227': -0.0, '213B': -1.0,  '152B': -1.0,  '231B': -1.0,  '144B': -1.0, '144': -0.0,'227A': 1.0,  '152': -0.0,  '152A': 1.0, '213A': 1.0,  '213': -0.0,  '231': 0.0, '231A': 1.0,  '144A': 1.0}
    # --- End IL16.py ---

# --- Begin INV24.py ---


class INV24(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['PMe3_TS', 'PMe3']
        self.exp_values = { '7': 43.2}
        self.testset_calculations = {'7': "-1 * ['PMe3'] +1 * ['PMe3_TS']"}
        self.charges = {'PMe3_TS': -0.0, 'PMe3': 0.0}
    # --- End INV24.py ---

# --- Begin ISO34.py ---


class ISO34(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['P28', 'E28', 'E30', 'P30']
        self.exp_values = {'27': 31.26, '29': 9.98}
        self.testset_calculations = {'27': "-1 * ['E28'] +1 * ['P28']",
              '29': "-1 * ['E30'] +1 * ['P30']"}
        self.charges = {'P28': 0.0, 'E28': 0.0, 'E30': -0.0, 'P30': 0.0}
    # --- End ISO34.py ---



# --- Begin MB1643.py ---


class MB1643(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['34', 'P2', 'H2', 'MgH2', 'LiH', 'BH3', 'O2', 'F2','11',  '19','AlH3','CH4', 'N2', 'SiH4']
        self.exp_values = {'10': 294.4058, '18': 664.5600, '33': 538.2642}
        self.testset_calculations = {'10': "-2 * ['11'] -12 * ['H2'] +4 * ['BH3'] +4 * ['CH4'] +1 * ['N2'] +1 * ['O2'] +1 * ['F2'] +2 * ['MgH2'] +2 * ['AlH3']",
            '18': "-2 * ['19'] -7 * ['H2'] +2 * ['LiH'] +4 * ['BH3'] +1 * ['O2'] +1 * ['F2'] +4 * ['AlH3'] +2 * ['P2'] +1 * ['S2']",
            '33': "-2 * ['34'] -10 * ['H2'] +2 * ['BH3'] +2 * ['CH4'] +1 * ['N2'] +2 * ['O2'] +1 * ['F2'] +2 * ['MgH2'] +2 * ['AlH3'] +2 * ['SiH4'] +1 * ['P2']"}
        self.charges = {'34': -0.0,'P2': -0.0, 'H2': -0.0, 'MgH2': 0.0, 'LiH': 0.0, 'BH3': -0.0, 'O2': -0.0, 'F2': -0.0,'11': -0.0,'19': 0.0,'AlH3': -0.0, 'CH4': -0.0, 'N2': 0.0, 'SiH4': -0.0}
    # --- End MB1643.py ---



# --- Begin PA26.py ---


class PA26(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = [ 'ch2sp', 'ch2s']
        self.exp_values = {'18': 188.3}
        self.testset_calculations = {'18': "+1 * ['ch2s'] -1 * ['ch2sp']"}
        self.charges = {'ch2sp': 1.0, 'ch2s': -0.0}
    # --- End PA26.py ---

# --- Begin PArel.py ---


class PArel(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['aminocoohbz2', 'aminocoohbz1']
        self.exp_values = {'12': 0.60}
        self.testset_calculations = {'12': "-1 * ['aminocoohbz2'] +1 * ['aminocoohbz1']"}
        self.charges = {'aminocoohbz2': 1.0, 'aminocoohbz1': 1.0}
    # --- End PArel.py ---



# --- Begin PNICO23.py ---


class PNICO23(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['18b', '13a', '18', '9',  '10b', '9b','10', '18a', '10a', '9a', '13b', '13']
        self.exp_values = {'8': 4.91, '9': 2.21, '12': 3.98,  '17': 2.35}
        self.testset_calculations = {'8': "-1 * ['9'] +1 * ['9a'] +1 * ['9b']",
              '9': "-1 * ['10'] +1 * ['10a'] +1 * ['10b']",
              '12': "-1 * ['13'] +1 * ['13a'] +1 * ['13b']",
              '17': "-1 * ['18'] +1 * ['18a'] +1 * ['18b']"}
        self.charges = {'18b': 0.0, '13a': -0.0, '18': -0.0, '9': -0.0, '10b': -0.0,  '9b': -0.0,  '10': -0.0,  '18a': -0.0, '10a': -0.0, '9a': -0.0,  '13b': -0.0,  '13': -0.0}
    # --- End PNICO23.py ---

# --- Begin PX13.py ---


class PX13(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['hf_6_ts', 'hf_6']
        self.exp_values = {'12': 16.6}
        self.testset_calculations = {'12': "-1 * ['hf_6'] +1 * ['hf_6_ts']"}
        self.charges = {'hf_6_ts': 0.0, 'hf_6': 0.0}
    # --- End PX13.py ---





# --- Begin RSE43.py ---


class RSE43(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['E41',  'E1',  'E45', 'E7','P29', 'E18','E38', 'P7','E34',  'P1', 'E29', 'P34', 'E20','P38', 'P18', 'P41','P22', 'P20', 'E22']
        self.exp_values = {'5': 1.4,'15': -6.5,  '17': -3.8,'19': 4.7, '26': -2.9,  '31': -11.5,  '35': -0.4,'38': -25.1}
        self.testset_calculations = {
            '5': "-1 * ['E7'] -1 * ['P1'] +1 * ['E1']+1 * ['P7']",
            '15': "-1 * ['E18'] -1 * ['P1'] +1 * ['E1']+1 * ['P18']",
            '17': "-1 * ['E20'] -1 * ['P1'] +1 * ['E1']+1 * ['P20']",
            '19': "-1 * ['E22'] -1 * ['P1'] +1 * ['E1']+1 * ['P22']",
            '26': "-1 * ['E29'] -1 * ['P1'] +1 * ['E1']+1 * ['P29']",
            '31': "-1 * ['E34'] -1 * ['P1'] +1 * ['E1']+1 * ['P34']",
            '35': "-1 * ['E38'] -1 * ['P1'] +1 * ['E1']+1 * ['P38']",
            '38': "-1 * ['E41'] -1 * ['P1'] +1 * ['E1']+1 * ['P41']",}
        self.charges = {'E41': -0.0, 'E1': 0.0, 'E45': 0.0, 'E7': 0.0, 'P29': 0.0, 'E18': -0.0, 'E38': 0.0, 
        'P7': 0.0, 'E34': -0.0,'P1': 0.0,  'E29': 0.0,  'P34': -0.0, 'E20': 0.0, 'P38': 0.0, 'P18': -0.0, 'P41': -0.0, 'P22': 1.0, 'P20': 0.0,'E22': 1.0}
    # --- End RSE43.py ---

# --- Begin S22.py ---


class S22(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['12', '12a']
        self.exp_values = {'11': 4.255}
        self.testset_calculations = {'11': "-1 * ['12'] +2 * ['12a']"}
        self.charges = {'12': 0.0, '12a': 0.0}
    # --- End S22.py ---

# --- Begin S66.py ---


class S66(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['04', '02', '04A',  '02B', '63B','54B','54',  '63','04B', '02A','63A',  '54A']
        self.exp_values = {'1': 5.59, '3': 8.10, '53': 3.28, '62': 3.80}
        self.testset_calculations = {'1': "+1 * ['02A'] +1 * ['02B'] -1 * ['02']",
              '3': "+1 * ['04A'] +1 * ['04B'] -1 * ['04']",
              '53': "+1 * ['54A'] +1 * ['54B'] -1 * ['54']",
              '62': "+1 * ['63A'] +1 * ['63B'] -1 * ['63']"}
        self.charges = {'04': -0.0, '02': -0.0, '04A': 0.0, '02B': -0.0, '63B': -0.0, '54B': 0.0,'54': 0.0,'63': 0.0,'04B': -0.0,'02A': 0.0,'63A': 0.0,'54A': 0.0}
    # --- End S66.py ---



# --- Begin SIE4x4.py ---


class SIE4x4(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['h2+_1.75','h']
        self.exp_values = {'3': 38.3}
        self.testset_calculations = {'3': "+1 * ['h'] -1 * ['h2+_1.75']"}
        self.charges = {'h2+_1.75': 1.0,'h': -0.0}
    # --- End SIE4x4.py ---

# --- Begin TAUT15.py ---


class TAUT15(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['10b', '10a']
        self.exp_values = {'14': -0.45}
        self.testset_calculations = {'14': "-1 * ['10a'] +1 * ['10b']"}
        self.charges = {'10b': 0.0, '10a': 0.0}
    # --- End TAUT15.py ---



# --- Begin W411.py ---


class W411(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['f',  'hoo',  'cl', 'cl2', 'ssh', 'ocs','clcn','b','n', 'cl2o','bef2','o', 's','b2', 'h', 'c', 'acetic', 'be']
        self.exp_values = {'47': 309.099, '52': 804.017,'88': 165.128,'93': 335.747,  '95': 285.447, '96': 175.533,'117': 59.750,'127': 101.457,'133': 67.459}
        self.testset_calculations = {'47': "-1 * ['bef2'] +1 * ['be'] +2 * ['f']",
              '52': "-1 * ['acetic'] +2 * ['c'] +2 * ['o'] +4 * ['h']",
              '88': "-1 * ['ssh'] +2 * ['s'] +1 * ['h']",
              '93': "-1 * ['ocs'] +1 * ['o'] +1 * ['c'] +1 * ['s']",
              '95': "-1 * ['clcn'] +1 * ['cl'] +1 * ['c'] +1 * ['n']",
              '96': "-1 * ['hoo'] +1 * ['h'] +2 * ['o']",
              '117': "-1 * ['cl2'] +2 * ['cl']",
              '127': "-1 * ['cl2o'] +2 * ['cl'] +1 * ['o']",
              '133': "-1 * ['b2'] +2 * ['b']"}
        self.charges = {'f': -0.0, 'hoo': 0.0,'cl': -0.0,'cl2': -0.0, 'ssh': -0.0,'ocs': -0.0,  'clcn': 0.0,'b': -0.0, 'n': -0.0,'cl2o': 0.0, 'bef2': 0.0,
       'o': -0.0, 's': -0.0, 'b2': 0.0,'h': 0.0, 'c': -0.0,'acetic': -0.0, 'be': 0.0}
    # --- End W411.py ---

# --- Begin WATER27.py ---


class WATER27(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['H2O', 'H2O6', 'H3OpH2O2', 'H3Op', 'H2O5']
        self.exp_values = {'3': 35.879, '4': 45.988, '15': 57.114}
        self.testset_calculations = {'3': "-1 * ['H2O5'] +5 * ['H2O']",
            '4': "-1 * ['H2O6'] +6 * ['H2O']",
            '15': "-1 * ['H3OpH2O2'] +1 * ['H3Op'] +2 * ['H2O']"}
        self.charges = {'H2O': 0.0, 'H2O6': -0.0,  'H3OpH2O2': 1.0,  'H3Op': 1.0,  'H2O5': -0.0}
    # --- End WATER27.py ---

# --- Begin WCPT18.py ---


class WCPT18(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['h2o', 'ts2', 'reac2',  'ts1h2o','reac1']
        self.exp_values = {'1': 36.21,  '9': 5.40}
        self.testset_calculations = {'1': "-1 * ['reac2'] +1 * ['ts2']",
                                     '9': "-1 * ['reac1'] -1 * ['h2o'] +1 * ['ts1h2o']",}
        self.charges = {'h2o': 0.0, 'ts2': 0.0,  'reac2': -0.0, 'ts1h2o': -0.0, 'reac1': 0.0}
    # --- End WCPT18.py ---

# --- Begin YBDE18.py ---


class YBDE18(TestsetClass):
    def __init__(self):
        super().__init__()
        self.weak = 1.0
        self.molecules = ['pme3-cbh22',  'pme3', 'ch2', 'nh3-cbh22', 'nh3-ch2', 'nme3-ch2',  'nme3', 'cbh22', 'nh3']
        self.exp_values = {'8': 32.58, '9': 28.87, '11': 42.81,'16': 66.59}
        self.testset_calculations = {
              '8': "-1 * ['nh3-cbh22'] +1 * ['nh3'] +1 * ['cbh22']",
              '9': "-1 * ['nh3-ch2'] +1 * ['nh3'] +1 * ['ch2']",
              '11': "-1 * ['nme3-ch2'] +1 * ['nme3'] +1 * ['ch2']",
              '16': "-1 * ['pme3-cbh22'] +1 * ['pme3'] +1 * ['cbh22']"}
        self.charges = {'pme3-cbh22': -0.0, 'pme3': 0.0, 'ch2': 0.0, 'nh3-cbh22': 0.0, 'nh3-ch2': 0.0, 'nme3-ch2': 0.0, 'nme3': -0.0, 'cbh22': -0.0, 'nh3': 0.0}
    # --- End YBDE18.py ---
