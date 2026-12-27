import numpy as np
import pandas as pd

CFG = {'A': dict(P0=583.5, T0=533.39, w=0.0231), 'B': dict(P0=240.44, T0=619.90, w=0.0146)}
for name in ['A', 'B']:
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    c = CFG[name]
    ph = ((t - c['T0']) / c['P0']) % 1.0
    print('=' * 80)
    print(name, 'annuli (nominal P)')
    edges = [0, 0.0231, 0.0462, 0.08, 0.12, 0.25, 0.46, 0.55, 0.75, 1.0]
    for a, b in zip(edges[:-1], edges[1:]):
        s = (ph >= a) & (ph < b)
        if s.sum():
            print('%.4f-%.4f n=%3d mean=%.3f median=%.3f' % (a, b, s.sum(), m[s].mean(), np.median(m[s])))
    if name == 'B':
        for a, b in [(0.0, 0.12), (0.12, 0.46), (0.46, 0.55), (0.55, 1.0)]:
            s = (ph >= a) & (ph < b)
            print('B wide regions %.2f-%.2f n=%d mean=%.3f' % (a, b, s.sum(), m[s].mean()))
        # outside both narrow and wide
        s = ~((ph < 0.0146) | (ph > 1 - 0.0146) | ((ph >= 0.12) & (ph < 0.46)))
        print('B baseline (no narrow/wide): n=%d mean=%.3f' % (s.sum(), m[s].mean()))

# clipped-sample nominal depths
for name in ['A', 'B']:
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    c = CFG[name]
    ph = ((t - c['T0']) / c['P0']) % 1.0
    med = np.median(m); mad = 1.4826 * np.median(np.abs(m - med))
    keep = np.abs(m - med) <= 5 * mad
    for wname, w in [('narrow', c['w'])] + ([('wide', None)] if name == 'B' else []):
        if w is None:
            sel = (ph >= 0.12) & (ph < 0.46)
        else:
            sel = (ph <= w) | (ph >= 1 - w)
        mi = m[sel & keep].mean(); mo = m[(~sel) & keep].mean(); so = m[(~sel) & keep].std(ddof=1)
        ni = (sel & keep).sum(); no = ((~sel) & keep).sum()
        print(name, wname, 'clipped: n_in', ni, 'depth %.3f err %.3f S %.2f' % (mi - mo, so * np.sqrt(1 / ni + 1 / no), (mi - mo) / (so * np.sqrt(1 / ni + 1 / no))))

# ASAS-3 annuli
a = pd.read_csv('teams/deepseek/asas3_A_good.csv')
ph = a.phase.values; m = a.MAG_0.values
print('=' * 80)
print('ASAS-3 annuli')
for lo, hi in [(0, 0.0231), (0.0231, 0.0462), (0.0462, 0.08), (0.08, 0.12), (0.12, 0.25), (0.25, 0.46),
               (0.46, 0.55), (0.55, 0.75), (0.75, 0.9769), (0.9769, 1.0)]:
    s = (ph >= lo) & (ph < hi)
    if s.sum():
        print('%.4f-%.4f n=%3d mean=%.3f' % (lo, hi, s.sum(), m[s].mean()))
print('ASAS3 baseline excluding narrow: n=%d mean=%.3f' % (((ph > 0.0231) & (ph < 1 - 0.0231)).sum(), m[(ph > 0.0231) & (ph < 1 - 0.0231)].mean()))
