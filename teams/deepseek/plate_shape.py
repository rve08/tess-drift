import numpy as np
import pandas as pd

CFG = {'A': dict(P0=583.5, T0=533.39), 'B': dict(P0=240.44, T0=619.90)}
for name in ['A', 'B']:
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    cfg = CFG[name]
    ph = ((t - cfg['T0']) / cfg['P0']) % 1.0
    print('=' * 90)
    print(name, 'nominal P', cfg['P0'], 'N', len(t), 'median', np.median(m), 'std', m.std(ddof=1),
          'MAD std', 1.4826 * np.median(np.abs(m - np.median(m))))
    # phase bins 0.02 around the circle
    bins = np.arange(0, 1.0001, 0.02)
    idx = np.digitize(ph, bins) - 1
    tab = []
    for i in range(len(bins) - 1):
        sel = idx == i
        if sel.sum():
            tab.append((round(bins[i], 2), sel.sum(), round(m[sel].mean(), 3), round(np.median(m[sel]), 3)))
    print('phase bins (start, n, mean, median):')
    for row in tab:
        print(row)
    # points in the narrow window at nominal
    w = 0.0231 if name == 'A' else 0.0146
    sel = (ph <= w) | (ph >= 1 - w)
    g = d[sel].copy()
    g['phase'] = ph[sel]
    g['year'] = (g.date_jd - 2415020.5) / 365.25 + 1900
    print('nominal narrow-window points:', len(g))
    print(g[['year', 'phase', 'magcal_magdep', 'magcal_local_rms', 'aflags', 'series', 'plate_number']].sort_values('phase').to_string(index=False))
    if name == 'B':
        selw = (ph >= 0.12) & (ph < 0.46)
        print('wide-window mean %.3f n %d; outside %.3f' % (m[selw].mean(), selw.sum(), m[~selw].mean()))
    # median by narrow .005 bins around 0
    print('fine bins around phase 0 (center, n, mean):')
    for c in np.arange(-0.05, 0.0501, 0.005):
        sel = np.abs(((ph + 0.5) % 1) - 0.5 - c) < 0.0025
        if sel.sum():
            print(round(c, 3), sel.sum(), round(m[sel].mean(), 3))
