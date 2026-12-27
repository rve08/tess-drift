import sys, os
sys.path.insert(0, 'teams/deepseek')
import numpy as np
import pandas as pd
from plate_vec import CFG, WINDOWS, S_grid

d = pd.read_csv('teams/deepseek/plate_good_B_primary.csv')
t = d.date_jd.values - 2457000.0
m0 = d.magcal_magdep.values
cfg = CFG['B']
grid = np.arange(-cfg['dP'], cfg['dP'] + 1e-9, cfg['step'])
wfun = WINDOWS['B']['narrow']
sw = np.load('teams/deepseek/cache/old_plates/primary_wrongS_B_narrow_10000.npy')
thr = np.percentile(sw, 99)
sel0 = wfun(((t - cfg['T0']) / cfg['P0']) % 1.0)
rng = np.random.default_rng(5353)
for dep in [0.6, 0.7, 0.8, 1.0, 1.2]:
    rec = 0
    for k in range(200):
        m = rng.permutation(m0).copy(); m[sel0] += dep
        S, D, ni = S_grid(t, m, cfg['P0'] + grid, cfg['T0'], wfun)
        rec += bool(np.isfinite(S).any() and np.nanmax(S) > thr)
    print(dep, rec)
