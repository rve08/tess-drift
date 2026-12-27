import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5

centers = [2420.94, 3145.49, 3625.79, 3864.03, 4345.91, 5068.35, 6031.53]
for c in centers:
    print(f'\n==== window around {c}')
    w = q[(q.t > c - 25) & (q.t < c + 25)].sort_values(['band', 'camera', 't'])
    for (b, cam), g in w.groupby(['band', 'camera']):
        med = q[(q.band == b) & (q.camera == cam)].mag.median()
        g = g.assign(dm=g.mag - med)
        print(f'--- {b} {cam}')
        print(g[['t', 'mag', 'dm', 'mag_err']].to_string(index=False))
