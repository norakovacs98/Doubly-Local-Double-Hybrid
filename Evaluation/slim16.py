# Auto-generated GMTKN55 test-set collection
# Combined on 2025-07-04T09:20:00.686289

# --- Begin ACONF.py ---




# --- Begin ADIM6.py ---


class ADIM6():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'AM2', 'AD2',]
        self.exp_values = {'0': 1.34}
        self.testset_calculations = {'0': "+2 * ['AM2'] -1 * ['AD2']"}
        self.charges = {'AM2': 0.0, 'AD2': 0.0}
    # --- End ADIM6.py ---

# --- Begin AHB21.py ---


class AHB21():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ '11B', '19A',  '15A',  '6B', '15B',  '14', '11', '6A','19B', '14B','15', '19', '11A', '14A','6' ]
        self.exp_values = {'5': -25.52, '10': -7.97,'13': -11.07, '14': -8.62, '18': -20.65}
        self.testset_calculations = {
              '5': "+1 * ['6'] -1 * ['6A'] -1 * ['6B']",
              '10': "+1 * ['11'] -1 * ['11A'] -1 * ['11B']",
              '13': "+1 * ['14'] -1 * ['14A'] -1 * ['14B']",
              '14': "+1 * ['15'] -1 * ['15A'] -1 * ['15B']",
              '18': "+1 * ['19'] -1 * ['19A'] -1 * ['19B']"}
        self.charges = {'11B': 0.0, '19A': -1.0, '15A': -1.0,  '6B': -0.0, '15B': 0.0,  '14': -1.0, '6': -1.0, 
                        '11': -1.0, '6A': -1.0, '19B': 0.0, '14B': -0.0, '15': -1.0,'19': -1.0,  '11A': -1.0, '14A': -1.0}
    # --- End AHB21.py ---

# --- Begin AL2X6.py ---


class AL2X6():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['al2cl6', 'alcl3']
        self.exp_values = {'2': 32.5}
        self.testset_calculations = {
              '2': "-1 * ['al2cl6'] +2 * ['alcl3']"}
        self.charges = { 'al2cl6': -0.0, 'alcl3': -0.0}
    # --- End AL2X6.py ---

# --- Begin ALK8.py ---


class ALK8():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'li_ch2n',  'li2_ch2n_2']
        self.exp_values = { '6': 56.55}
        self.testset_calculations = {
              '6': "-1 * ['li2_ch2n_2'] +2 * ['li_ch2n']"}
        self.charges = { 'li_ch2n': 0.0, 'li2_ch2n_2': 0.0}
    # --- End ALK8.py ---

# --- Begin ALKBDE10.py ---


class ALKBDE10():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'lif',  'f',  'li']
        self.exp_values = {'5': 139.2}
        self.testset_calculations = {
              '5': "-1 * ['lif'] +1 * ['li'] +1 * ['f']",}
        self.charges = {'lif': 0.0,  'f': -0.0,  'li': -0.0}
    # --- End ALKBDE10.py ---

# --- Begin AMINO20x4.py ---




# --- Begin BH76.py ---


class BH76():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'h', 'n2o', 'n2ohts', 'ch3cl', 'cl-', 'clch3clts',
            'clch3clcomp', 'hcl', 'RKT01', 'oh', 'ch3', 'RKT11',
            'NH2', 'CH4', 'RKT21', 'ch3f', 'fch3clts', 'fch3clcomp1'
        ]
        self.exp_values = {'0': 17.7,  '17': 2.5, '18': 13.5, '21': 19.80, '22':3.50, '38': 6.1, '57': 8.9, '72': 13.9}
        self.testset_calculations = {
            '0': "-1 * ['h'] -1 * ['n2o'] +1 * ['n2ohts']",
              '17': "-1 * ['ch3cl'] -1 * ['cl-'] +1 * ['clch3clts']",
              '18': "-1 * ['clch3clcomp'] +1 * ['clch3clts']",
              '21': "-1 * ['cl-'] -1 * ['ch3f'] +1 * ['fch3clts']",
              '22': "-1 * ['fch3clcomp1'] +1 * ['fch3clts']",
              '38': "-1 * ['h'] -1 * ['hcl'] +1 * ['RKT01']",
              '57': "-1 * ['oh'] -1 * ['ch3'] +1 * ['RKT11']",
              '72': "-1 * ['NH2'] -1 * ['CH4'] +1 * ['RKT21']"}
        self.charges = {
            'h': -0.0,
            'n2o': -0.0,
            'n2ohts': -0.0,
            'ch3cl': -0.0,
            'cl-': -1.0,
            'clch3clts': -1.0,
            'clch3clcomp': -1.0,
            'hcl': 0.0,
            'RKT01': -0.0,
            'oh': 0.0,
            'ch3': 0.0,
            'RKT11': 0.0,
            'NH2': -0.0,
            'CH4': -0.0,
            'RKT21': 0.0,
            'fch3clts': -1.0,
            'fch3clcomp1': -1.0,
            'ch3f': 0.0 
        }
    # --- End BH76.py ---






# --- Begin BHDIV10.py ---


class BHDIV10():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['ed9',  'ts9']
        self.exp_values = { '8': 65.84}
        self.testset_calculations = {
              '8': "-1 * ['ed9'] +1 * ['ts9']"}
        self.charges = {'ed9': 0.0, 'ts9': 0.0}
    # --- End BHDIV10.py ---

# --- Begin BHPERI.py ---


class BHPERI():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            '13r_4', '13_c2h4', '13ts_4a',
            '13r_6', '13ts_6a',
            '13r_8', '13ts_8a',
            '13r_9', '13ts_9a'
        ]
        self.exp_values = { '13': 11.8, '15': 4.7, '17': 5.9, '18': 0.5}
        self.testset_calculations = {
              '13': "-1 * ['13r_4'] -1 * ['13_c2h4'] +1 * ['13ts_4a']",
              '15': "-1 * ['13r_6'] -1 * ['13_c2h4'] +1 * ['13ts_6a']",
              '17': "-1 * ['13r_8'] -1 * ['13_c2h4'] +1 * ['13ts_8a']",
              '18': "-1 * ['13r_9'] -1 * ['13_c2h4'] +1 * ['13ts_9a']"}
        self.charges = {
            '13r_4': -0.0,
            '13_c2h4': 0.0,
            '13ts_4a': 0.0,
            '13r_6': -0.0,
            '13ts_6a': -0.0,
            '13r_8': 0.0,
            '13ts_8a': 0.0,
            '13r_9': -0.0,
            '13ts_9a': 0.0
        }

# --- Begin BHROT27.py ---


class BHROT27():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'ethylthiourea_0',  'ethylthiourea_TS2',  'h2o2',  'h2o2_cis']
        self.exp_values = {'7': 7.17,  '26': 17.08}
        self.testset_calculations = {
              '7': "-1 * ['h2o2'] +1 * ['h2o2_cis']",
              '26': "-1 * ['ethylthiourea_0'] +1 * ['ethylthiourea_TS2']"}
        self.charges = {'ethylthiourea_0': 0.0,  'ethylthiourea_TS2': 0.0, 'h2o2': -0.0,  'h2o2_cis': 0.0}
    # --- End BHROT27.py ---

# --- Begin BSR36.py ---




# --- Begin BUT14DIOL.py ---


class BUT14DIOL():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'B1', 'B4', 'B15', 'B25', 'B28',
            'B31', 'B46', 'B53', 'B54'
        ]
        self.exp_values = {'2': 1.31, '13': 2.42,  '23': 2.72, '26': 2.72,  '29': 2.85,  '44': 3.18,
                            '51': 3.42, '52': 3.15}
        self.testset_calculations = {
              '2': "-1 * ['B1'] +1 * ['B4']",
              '13': "-1 * ['B1'] +1 * ['B15']",
              '23': "-1 * ['B1'] +1 * ['B25']",
              '26': "-1 * ['B1'] +1 * ['B28']",
              '29': "-1 * ['B1'] +1 * ['B31']",
              '44': "-1 * ['B1'] +1 * ['B46']",
              '51': "-1 * ['B1'] +1 * ['B53']",
              '52': "-1 * ['B1'] +1 * ['B54']"}
        self.charges = {
            'B1': -0.0,
            'B4': -0.0,
            'B15': -0.0,
            'B25': -0.0,
            'B28': 0.0,
            'B31': -0.0,
            'B46': 0.0,
            'B53': 0.0,
            'B54': 0.0
        }
    # --- End BUT14DIOL.py ---



# --- Begin CARBHB12.py ---


class CARBHB12():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['2O_A','2O',  '2O_B']
        self.exp_values = {'1': 6.047}
        self.testset_calculations = {
              '1': "-1 * ['2O'] +1 * ['2O_A'] +1 * ['2O_B']",}
        self.charges = {'2O_A': -0.0,  '2O': 0.0, '2O_B': 0.0}
    # --- End CARBHB12.py ---




# --- Begin DC13.py ---


class DC13():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'ethen', 'ch2n2', '13dip',
            'be4', 'be',
            'C6Cl6', 'HCL', 'C6H6', 'CL2'
        ]
        self.exp_values = {'6': -38.9, '7': -92.0, '12': 152.6}
        self.testset_calculations = {
              '6': "-1 * ['ethen'] -1 * ['ch2n2'] +1 * ['13dip']",
              '7': "+1 * ['be4'] -4 * ['be']",
              '12': "-1 * ['C6Cl6'] -6 * ['HCL'] +1 * ['C6H6'] +6 * ['CL2']"}
        self.charges = {
            'ethen': 0.0,
            'ch2n2': -0.0,
            '13dip': 0.0,
            'be4': 0.0,
            'be': -0.0,
            'C6Cl6': 0.0,
            'HCL': 0.0,
            'C6H6': -0.0,
            'CL2': -0.0
        }
    # --- End DC13.py ---

# --- Begin DIPCS10.py ---


class DIPCS10():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'ch2o_2+','ch2o']
        self.exp_values = {'5': 747.6}
        self.testset_calculations = {
              '5': "-1 * ['ch2o'] +1 * ['ch2o_2+']"}
        self.charges = { 'ch2o_2+': 2.0,  'ch2o': 0.0}
    # --- End DIPCS10.py ---

# --- Begin FH51.py ---


class FH51():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            '1-pentene', 'trans-2-pentene',
            'C2H5CO2H', 'NH3', 'C2H5CONH2', 'H2O'
        ]
        self.exp_values = { '44': -2.11, '48': -0.43}
        self.testset_calculations = {
              '44': "-1 * ['1-pentene'] +1 * ['trans-2-pentene']",
              '48': "-1 * ['C2H5CO2H'] -1 * ['NH3'] +1 * ['C2H5CONH2'] +1 * ['H2O']"}
        self.charges = {
            '1-pentene': 0.0,
            'trans-2-pentene': 0.0,
            'C2H5CO2H': -0.0,
            'NH3': 0.0,
            'C2H5CONH2': -0.0,
            'H2O': 0.0
        }
    # --- End FH51.py ---

# --- Begin G21EA.py ---


class G21EA():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'EA_8n', 'EA_8']
        self.exp_values = {'7': 27.9}
        self.testset_calculations = {
              '7': "+1 * ['EA_8n'] -1 * ['EA_8']"}
        self.charges = { 'EA_8n': -0.0,  'EA_8': -1.0}
    # --- End G21EA.py ---

# --- Begin G21IP.py ---


class G21IP():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'IP_67',  '18', '20',  'IP_64']
        self.exp_values = {'20': 255.387,  '23': 227.822}
        self.testset_calculations = {
              '20': "+1 * ['IP_64'] -1 * ['18']",
              '23': "+1 * ['IP_67'] -1 * ['20']"}
        self.charges = {'IP_67': 1.0,  '20': -0.0, '18': 0.0,'IP_64': 1.0}
    # --- End G21IP.py ---

# --- Begin G2RC.py ---


class G2RC():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            '39', '45', '51', '25', '26', '88', '1'
        ]
        self.exp_values = {'8': -27.30, '12': -32.71, '16': -49.20 }
        self.testset_calculations = {
              '8': "-1 * ['39'] -1 * ['45'] +2 * ['51']",
              '12': "-1 * ['25'] -1 * ['26'] +1 * ['88']",
              '16': "-1 * ['25'] -1 * ['1'] +1 * ['26']"}
        self.charges = {
            '39': 0.0,
            '45': -0.0,
            '51': 0.0,
            '25': 0.0,
            '26': 0.0,
            '88': 0.0,
            '1': 0.0
        }
    # --- End G2RC.py ---

# --- Begin HAL59.py ---


class HAL59():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'NCH_PhI', 'NCH', 'PhI',
            'NH3_NBS', 'NH3', 'NBS',
            'NCH_NIS', 'NIS',
            'MeI_FMe', 'MeI', 'FMe'
        ]
        self.exp_values = { '7': 1.87,  '17': 8.02, '22': 5.91, '33': 1.70}
        self.testset_calculations = {
              '7': "-1 * ['NCH_PhI'] +1 * ['NCH'] +1 * ['PhI']",
              '17': "-1 * ['NH3_NBS'] +1 * ['NH3'] +1 * ['NBS']",
              '22': "-1 * ['NCH_NIS'] +1 * ['NCH'] +1 * ['NIS']",
              '33': "-1 * ['MeI_FMe'] +1 * ['MeI'] +1 * ['FMe']",}
        self.charges = {
            'NCH_PhI': -0.0,
            'NCH': -0.0,
            'PhI': 0.0,
            'NH3_NBS': -0.0,
            'NH3': -0.0,
            'NBS': -0.0,
            'NCH_NIS': -0.0,
            'NIS': -0.0,
            'MeI_FMe': -0.0,
            'MeI': 0.0,
            'FMe': 0.0
        }
    # --- End HAL59.py ---

# --- Begin HEAVY28.py ---


class HEAVY28():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'bih3_hi', 'bih3', 'hi',
            'pbh4_h2o', 'pbh4', 'h2o',
            'pbh4_teh2', 'teh2',
            'teh2_2',
            'teh2_hi',
            'teh2_nh3', 'nh3'
        ]
        self.exp_values = {'5': 1.30, '9': 0.36, '13': 0.65,  '21': 0.52, '26': 0.80, '27': 3.35}
        self.testset_calculations = {
              '5': "-1 * ['bih3_hi'] +1 * ['bih3'] +1 * ['hi']",
              '9': "-1 * ['pbh4_h2o'] +1 * ['pbh4'] +1 * ['h2o']",
              '13': "-1 * ['pbh4_teh2'] +1 * ['pbh4'] +1 * ['teh2']",
              '21': "-1 * ['teh2_2'] +2 * ['teh2']",
              '26': "-1 * ['teh2_hi'] +1 * ['teh2'] +1 * ['hi']",
              '27': "-1 * ['teh2_nh3'] +1 * ['teh2'] +1 * ['nh3']"}
        self.charges = {
            'bih3_hi': 0.0,
            'bih3': 0.0,
            'hi': 0.0,
            'pbh4_h2o': -0.0,
            'pbh4': 0.0,
            'h2o': 0.0,
            'pbh4_teh2': -0.0,
            'teh2': 0.0,
            'teh2_2': -0.0,
            'teh2_hi': -0.0,
            'teh2_nh3': -0.0,
            'nh3': -0.0
        }
    # --- End HEAVY28.py ---

# --- Begin HEAVYSB11.py ---



# --- Begin ICONF.py ---


class ICONF():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['P7H7_2', 'P7H7_1']
        self.exp_values = {'9': 1.40}
        self.testset_calculations = {
              '9': "-1 * ['P7H7_1'] +1 * ['P7H7_2']"}
        self.charges = {'P7H7_2': -0.0, 'P7H7_1': -0.0}
    # --- End ICONF.py ---

# --- Begin IDISP.py ---




# --- Begin IL16.py ---


class IL16():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ '229', '229B',  '148A',  '148', '148B', '229A']
        self.exp_values = {'3': -105.01,  '13': -106.53}
        self.testset_calculations = {
              '3': "+1 * ['148'] -1 * ['148A'] -1 * ['148B']",
              '13': "+1 * ['229'] -1 * ['229A'] -1 * ['229B']"}
        self.charges = { '229': -0.0, '229B': -1.0, '148A': 1.0,  '148': 0.0, '148B': -1.0, '229A': 1.0}
    # --- End IL16.py ---






# --- Begin ISO34.py ---


class ISO34():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['E5',  'E4',  'E31',  'P31']
        self.exp_values = {'4': 1.23,  '30': 15.23}
        self.testset_calculations = {
              '4': "-1 * ['E5'] +1 * ['E4']",
              '30': "-1 * ['E31'] +1 * ['P31']"}
        self.charges = { 'E5': 0.0,  'E4': 0.0, 'E31': -0.0,  'P31': -0.0}
    # --- End ISO34.py ---





# --- Begin MB1643.py ---


class MB1643():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            '11', 'H2', 'BH3', 'CH4', 'N2', 'O2', 'F2',
            'MgH2', 'AlH3', '32', 'LiH', 'SiH4', 'S2',
            '34', 'P2', '39', 'NaH', 'Cl2'
        ]
        self.exp_values = {'10': 294.4058, '31': 685.5818, '33': 538.2642, '38': 436.4044}
        self.testset_calculations = {
            '10': "-2 * ['11'] -12 * ['H2'] +4 * ['BH3'] +4 * ['CH4'] +1 * ['N2'] +1 * ['O2'] +1 * ['F2'] +2 * ['MgH2'] +2 * ['AlH3']",
            '31': "-2 * ['32'] -11 * ['H2'] +2 * ['LiH'] +6 * ['BH3'] +1 * ['N2'] +2 * ['F2'] +2 * ['AlH3'] +2 * ['SiH4'] +1 * ['S2']",
            '33': "-2 * ['34'] -10 * ['H2'] +2 * ['BH3'] +2 * ['CH4'] +1 * ['N2'] +2 * ['O2'] +1 * ['F2'] +2 * ['MgH2'] +2 * ['AlH3'] +2 * ['SiH4'] +1 * ['P2']",
            '38': "-2 * ['39'] -5 * ['H2'] +2 * ['LiH'] +2 * ['BH3'] +4 * ['CH4'] +2 * ['F2'] +2 * ['NaH'] +1 * ['Cl2']"}
        self.charges = {
            '11': -0.0,
            'H2': -0.0,
            'BH3': -0.0,
            'CH4': -0.0,
            'N2': 0.0,
            'O2': -0.0,
            'F2': -0.0,
            'MgH2': 0.0,
            'AlH3': -0.0,
            '32': 0.0,
            'LiH': 0.0,
            'SiH4': -0.0,
            'S2': -0.0,
            '34': -0.0,
            'P2': -0.0,
            '39': -0.0,
            'NaH': 0.0,
            'Cl2': -0.0
        }
    # --- End MB1643.py ---




# --- Begin PA26.py ---


class PA26():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'h2', 'h2p',
            'ch2s', 'ch2sp',
            'T', 'Tp'
        ]
        self.exp_values = { '11': 106.2,  '18': 188.3, '23': 210.7}
        self.testset_calculations = {
              '11': "+1 * ['h2'] -1 * ['h2p']",
              '18': "+1 * ['ch2s'] -1 * ['ch2sp']",
              '23': "+1 * ['T'] -1 * ['Tp']"}
        self.charges = {
            'h2': -0.0,
            'h2p': 1.0,
            'ch2s': -0.0,
            'ch2sp': 1.0,
            'T': -0.0,
            'Tp': 1.0
        }




# --- Begin PNICO23.py ---


class PNICO23():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ '5b',  '5a', '5']
        self.exp_values = { '4': 2.86 }
        self.testset_calculations = {
              '4': "-1 * ['5'] +1 * ['5a'] +1 * ['5b']",
              }
        self.charges = {'5b': 0.0,  '5a': 0.0, '5': 0.0}
    # --- End PNICO23.py ---

# --- Begin PX13.py ---


class PX13():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'h2o_2', 'h2o_2_ts',
            'hf_3', 'hf_3_ts',
            'hf_6', 'hf_6_ts'
        ]
        self.exp_values = { '3': 48.6, '9': 20.7, '12': 16.6}
        self.testset_calculations = {
              '3': "-1 * ['h2o_2'] +1 * ['h2o_2_ts']",
              '9': "-1 * ['hf_3'] +1 * ['hf_3_ts']",
              '12': "-1 * ['hf_6'] +1 * ['hf_6_ts']"}
        self.charges = {
            'h2o_2': -0.0,
            'h2o_2_ts': -0.0,
            'hf_3': -0.0,
            'hf_3_ts': -0.0,
            'hf_6': 0.0,
            'hf_6_ts': 0.0
        }
    # --- End PX13.py ---

# --- Begin RC21.py ---


class RC21():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [ 'me',  '4e', '4p']
        self.exp_values = { '9': 45.16}
        self.testset_calculations = {
              '9': "-1 * ['4e'] +1 * ['4p'] +1 * ['me']"}
        self.charges = { 'me': 0.0, '4e': 1.0, '4p': 1.0}
    # --- End RC21.py ---

# --- Begin RG18.py ---


class RG18():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'ar3', 'ar',
            'c2h6Ar', 'c2h6',
            'bzNe', 'ne', 'bz'
        ]
        self.exp_values = {
            '4':  0.77,  # RG18:5 in Slim16
            '15': 0.54,  # RG18:16 in Slim16
            '16': 0.40   # RG18:17 in Slim16
        }
        self.testset_calculations = {
            '4':  "-1 * ['ar3'] +3 * ['ar']",
            '15': "-1 * ['c2h6Ar'] +1 * ['ar'] +1 * ['c2h6']",
            '16': "-1 * ['bzNe'] +1 * ['ne'] +1 * ['bz']"
        }
        self.charges = {
            'ar3': 0.0,
            'ar':  0.0,
            'c2h6Ar': -0.0,
            'c2h6': 0.0,
            'bzNe': 0.0,
            'ne':  0.0,
            'bz': -0.0
        }
    # --- End RG18.py ---

# --- Begin RSE43.py ---


class RSE43():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'E21', 'P21', 'P1', 'E1',
            'E35', 'P35'
        ]
        self.exp_values = {
            '18': -12.50,  # from Slim16 RSE43:19
            '32': -9.10    # from Slim16 RSE43:33
        }
        self.testset_calculations = {
            '18': "-1 * ['E21'] +1 * ['P21'] -1 * ['P1'] +1 * ['E1']",
            '32': "-1 * ['E35'] +1 * ['P35'] -1 * ['P1'] +1 * ['E1']"
        }
        self.charges = {
            'E21': -0.0,
            'P21': -0.0,
            'P1':  0.0,
            'E1':  0.0,
            'E35': -0.0,
            'P35':  0.0
        }
    # --- End RSE43.py ---

# --- Begin S22.py ---




# --- S66 (Slim16 subset) ---
class S66():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            '10A','10B','10',
            '20A','20B','20',
            '32A','32B','32'
        ]
        self.exp_values = {
            '9':  4.16,   # S66:10 -> 9
            '19': 19.09,  # S66:20 -> 19
            '31': 3.74    # S66:32 -> 31
        }
        self.testset_calculations = {
            '9':  "+1 * ['10A'] +1 * ['10B'] -1 * ['10']",
            '19': "+1 * ['20A'] +1 * ['20B'] -1 * ['20']",
            '31': "+1 * ['32A'] +1 * ['32B'] -1 * ['32']"
        }
        self.charges = {
            '10A': 0.0, '10B': 0.0, '10': 0.0,
            '20A': -0.0, '20B': -0.0, '20': -0.0,
            '32A': -0.0, '32B': -0.0, '32': -0.0
        }
# --- End S66 ---
# --- Begin SCONF.py ---


# --- SIE4x4 (Slim16 subset) ---
class SIE4x4():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['h', 'h2+_1.25', 'nh3', 'nh3+', 'nh32+_1.0']
        self.exp_values = {
            '1': 58.90,  # SIE4x4:2  -> 1
            '8': 35.90   # SIE4x4:9  -> 8
        }
        self.testset_calculations = {
            '1': "+1 * ['h'] -1 * ['h2+_1.25']",
            '8': "+1 * ['nh3'] +1 * ['nh3+'] -1 * ['nh32+_1.0']"
        }
        self.charges = {
            'h': -0.0,
            'h2+_1.25': 1.0,
            'nh3': 0.0,
            'nh3+': 1.0,
            'nh32+_1.0': 1.0
        }
# --- End SIE4x4 ---


# --- TAUT15 (Slim16 subset) ---
class TAUT15():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['4a','4b','7a','7b','8a','8b']
        self.exp_values = {
            '5':  0.93,  # TAUT15:6  -> 5
            '11': 2.15,  # TAUT15:12 -> 11
            '12': 0.55   # TAUT15:13 -> 12
        }
        self.testset_calculations = {
            '5':  "-1 * ['4a'] +1 * ['4b']",
            '11': "-1 * ['7a'] +1 * ['7b']",
            '12': "-1 * ['8a'] +1 * ['8b']"
        }
        self.charges = {
            '4a': 0.0, '4b': 0.0,
            '7a': 0.0, '7b': 0.0,
            '8a': 0.0, '8b': 0.0
        }
# --- End TAUT15 ---

# --- W411 (Slim16 subset) ---
class W411():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'ch3f','c','f','h',
            'acetic','o','h',
            'c2h2','h',
            'hnc','h','n','c','o',
            'hocl','h','o','cl',
            'cn','c','n',
            's2','s',
            's2o','s','o',
            'f2o','f','o'
        ]
        self.exp_values = {
            '22': 422.96,  # W4-11:23 -> 22
            '52': 804.02,  # W4-11:53 -> 52
            '53': 405.52,  # W4-11:54 -> 53
            '72': 298.20,  # W4-11:73 -> 72
            '89': 166.23,  # W4-11:90 -> 89
            '106': 181.35, # W4-11:107 -> 106
            '115': 104.25, # W4-11:116 -> 115
            '121': 208.78, # W4-11:122 -> 121
            '132': 93.78   # W4-11:133 -> 132
        }
        self.testset_calculations = {
            '22': "-1 * ['ch3f'] +1 * ['c'] +1 * ['f'] +3 * ['h']",
            '52': "-1 * ['acetic'] +2 * ['c'] +2 * ['o'] +4 * ['h']",
            '53': "-1 * ['c2h2'] +2 * ['c'] +2 * ['h']",
            '72': "-1 * ['hnc'] +1 * ['h'] +1 * ['c'] +1 * ['n']",
            '89': "-1 * ['hocl'] +1 * ['h'] +1 * ['o'] +1 * ['cl']",
            '106': "-1 * ['cn'] +1 * ['c'] +1 * ['n']",
            '115': "-1 * ['s2'] +2 * ['s']",
            '121': "-1 * ['s2o'] +2 * ['s'] +1 * ['o']",
            '132': "-1 * ['f2o'] +2 * ['f'] +1 * ['o']"
        }
        self.charges = {
            'ch3f': 0.0, 'c': 0.0, 'f': 0.0, 'h': 0.0,
            'acetic': 0.0, 'o': 0.0,
            'c2h2': 0.0,
            'hnc': 0.0, 'n': 0.0,
            'hocl': 0.0, 'cl': 0.0,
            'cn': 0.0,
            's2': 0.0, 's': 0.0,
            's2o': 0.0,
            'f2o': 0.0
        }
# --- End W411 ---


# --- WATER27 (Slim16 subset) ---
class WATER27():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['OHmH2O','OHm','H2O']
        self.exp_values = {
            '19': 26.60  # WATER27:20 -> 19
        }
        self.testset_calculations = {
            '19': "-1 * ['OHmH2O'] +1 * ['OHm'] +1 * ['H2O']"
        }
        self.charges = {
            'OHmH2O': -1.0,
            'OHm': -1.0,
            'H2O': 0.0
        }
# --- End WATER27 ---

# --- WCPT18 (Slim16 subset) ---
class WCPT18():
    def __init__(self):
        self.weak = 1.0
        self.molecules = ['reac3','h2o','ts3h2o']
        self.exp_values = {
            '11': 28.78  # WCPT18:12 -> 11
        }
        self.testset_calculations = {
            '11': "-1 * ['reac3'] -1 * ['h2o'] +1 * ['ts3h2o']"
        }
        self.charges = {
            'reac3': 0.0,
            'h2o': 0.0,
            'ts3h2o': 0.0
        }
# --- End WCPT18 ---


# --- YBDE18 (Slim16 subset) ---
class YBDE18():
    def __init__(self):
        self.weak = 1.0
        self.molecules = [
            'f2s-cbh22','f2s','cbh22',
            'h2s-cbh22','h2s',
            'me2s-cbh22','me2s',
            'pf3-cbh22','pf3'
        ]
        self.exp_values = {
            '0': 57.17,  # YBDE18:1  -> 0
            '2': 20.96,  # YBDE18:3  -> 2
            '4': 38.99,  # YBDE18:5  -> 4
            '12': 52.28  # YBDE18:13 -> 12
        }
        self.testset_calculations = {
            '0': "-1 * ['f2s-cbh22'] +1 * ['f2s'] +1 * ['cbh22']",
            '2': "-1 * ['h2s-cbh22'] +1 * ['h2s'] +1 * ['cbh22']",
            '4': "-1 * ['me2s-cbh22'] +1 * ['me2s'] +1 * ['cbh22']",
            '12': "-1 * ['pf3-cbh22'] +1 * ['pf3'] +1 * ['cbh22']"
        }
        self.charges = {
            'f2s-cbh22': 0.0, 'f2s': 0.0, 'cbh22': 0.0,
            'h2s-cbh22': 0.0, 'h2s': 0.0,
            'me2s-cbh22': 0.0, 'me2s': 0.0,
            'pf3-cbh22': 0.0, 'pf3': 0.0
        }
# --- End YBDE18 ---



