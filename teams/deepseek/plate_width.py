import numpy as np
import pandas as pd

CFG = {'A': (583.5, 533.39), 'B': (240.44, 619.90)}
for name in ['A', 'B']:
    P0, T0 = CFG[name]
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    ph = ((t - T0) / P0) % 1.0
    print('=' * 60, name)
    for w in [0.01, 0.0146, 0.02, 0.0231, 0.03, 0.04, 0.05, 0.07]:
        sel = (ph <= w) | (ph >= 1 - w)
        if sel.sum() < 2:
            continue
        mi, mo = m[sel].mean(), m[~sel].mean()
        so = m[~sel].std(ddof=1)
        S = (mi - mo) / (so * np.sqrt(1 / sel.sum() + 1 / (~sel).sum()))
        print('w %.4f n_in %3d depth %+.3f S %.2f' % (w, sel.sum(), mi - mo, S))
# ASAS-3
a = pd.read_csv('teams/deepseek/asas3_A_good.csv')
ph = a.phase.values; m = a.MAG_0.values
print('=' * 60, 'ASAS3 A')
for w in [0.01, 0.015, 0.02, 0.0231, 0.03, 0.04, 0.05]:
    sel = (ph <= w) | (ph >= 1 - w)
    mi, mo = m[sel].mean(), m[~sel].mean(); so = m[~sel].std(ddof=1)
    S = (mi - mo) / (so * np.sqrt(1 / sel.sum() + 1 / (~sel).sum()))
    print('w %.4f n_in %3d depth %+.3f S %.2f' % (w, sel.sum(), mi - mo, S))
