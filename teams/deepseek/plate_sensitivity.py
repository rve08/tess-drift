"""Indicative sensitivity: inject a fade into phase-shuffled copies of the same
magnitudes and count how often S_obs exceeds the 99th percentile of the 10,000
wrong-lap distribution (post-hoc extra check, not in the frozen rule)."""
import os

import numpy as np
import pandas as pd

from plate_vec import CFG, WINDOWS, S_grid

TEAM = 'teams/deepseek'
OUT = os.path.join(TEAM, 'cache/old_plates')
RNG = np.random.default_rng(4242)

for name in ['A', 'B']:
    d = pd.read_csv(os.path.join(TEAM, f'plate_good_{name}_primary.csv'))
    t = d.date_jd.values - 2457000.0
    m0 = d.magcal_magdep.values
    cfg = CFG[name]
    grid = np.arange(-cfg['dP'], cfg['dP'] + 1e-9, cfg['step'])
    for wname, wfun in WINDOWS[name].items():
        sw = np.load(os.path.join(OUT, f'primary_wrongS_{name}_{wname}_10000.npy'))
        thr = np.percentile(sw, 99)
        ph0 = ((t - cfg['T0']) / cfg['P0']) % 1.0
        sel0 = wfun(ph0)
        print('===', name, wname, 'n', len(t), 'threshold S99', round(float(thr), 2))
        for dep in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]:
            rec = 0
            ns = 200
            for k in range(ns):
                m = RNG.permutation(m0).copy()
                m[sel0] += dep
                S, D, n_in = S_grid(t, m, cfg['P0'] + grid, cfg['T0'], wfun)
                if np.isfinite(S).any() and np.nanmax(S) > thr:
                    rec += 1
            print('   depth %.1f: recovered %d/%d = %.2f' % (dep, rec, ns, rec / ns))
