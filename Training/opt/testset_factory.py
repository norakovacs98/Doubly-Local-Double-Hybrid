"""
Creates single instances of all test set classes
and returns them as a dictionary {name: object}.
Modify/import here only when adding a new test set.
"""
from debugtest import debugtest
from BH76_full import BH76_full
from W417 import W417
# from FracP import FracP
from slim20 import ACONF
# from ADIM6 import ADIM6
from slim20 import AHB21
from slim20 import ALKBDE10
from slim20 import AMINO20x4
from slim20 import BH76
# from slim20 import BH76RC
from slim20 import BHPERI
# from BHROT27 import BHROT27
from slim20 import BSR36
from slim20 import BUT14DIOL
# from CARBHB12 import CARBHB12
from slim20 import CDIE20
# from CHB6 import CHB6
# from DC13 import DC13
from slim20 import FH51
from slim20 import G21EA
from slim20 import G21IP
from slim20 import G2RC
from slim20 import HAL59
from slim20 import HEAVY28
from slim20 import ICONF
from slim20 import IL16
from slim20 import INV24
from slim20 import ISO34
# from slim20 import ISOL24
from slim20 import MB1643
# from MCONF import MCONF
from slim20 import PA26
from slim20 import PArel
# from PCONF21 import PCONF21
from slim20 import PNICO23
from slim20 import PX13
# from RC21 import RC21
# from RG18 import RG18
from slim20 import RSE43
from slim20 import S22
from slim20 import S66
# from SCONF import SCONF
from slim20 import SIE4x4
from slim20 import TAUT15
from slim20 import W411
from slim20 import WATER27
from slim20 import WCPT18
from slim20 import YBDE18


def instantiate() -> dict:
    """Returns a dictionary {testset_name: class_instance}."""
    return {
        'debugtest': debugtest(),
        'W417': W417(),
        'BH76_full': BH76_full(),
        'ACONF': ACONF(),
        # 'ADIM6': ADIM6(),
        'AHB21': AHB21(),
        'ALKBDE10': ALKBDE10(),
        'AMINO20x4': AMINO20x4(),
        'BH76': BH76(),
        # 'BH76RC': BH76RC(),
        'BHPERI': BHPERI(),
        # 'BHROT27': BHROT27(),
        'BSR36': BSR36(),
        'BUT14DIOL': BUT14DIOL(),
        # 'CARBHB12': CARBHB12(),
        'CDIE20': CDIE20(),
        # 'CHB6': CHB6(),
        # 'DC13': DC13(),
        'FH51': FH51(),
        'G21EA': G21EA(),
        'G21IP': G21IP(),
        'G2RC': G2RC(),
        'HAL59': HAL59(),
        'HEAVY28': HEAVY28(),
        'ICONF': ICONF(),
        'IL16': IL16(),
        'INV24': INV24(),
        'ISO34': ISO34(),
        # 'ISOL24': ISOL24(),
        'MB1643': MB1643(),
        # 'MCONF': MCONF(),
        'PA26': PA26(),
        'PArel': PArel(),
        # 'PCONF21': PCONF21(),
        'PNICO23': PNICO23(),
        'PX13': PX13(),
        # 'RC21': RC21(),
        # 'RG18': RG18(),
        'RSE43': RSE43(),
        'S22': S22(),
        'S66': S66(),
        # 'SCONF': SCONF(),
        'SIE4x4': SIE4x4(),
        'TAUT15': TAUT15(),
        'W411': W411(),
        'WATER27': WATER27(),
        'WCPT18': WCPT18(),
        'YBDE18': YBDE18(),
    }
