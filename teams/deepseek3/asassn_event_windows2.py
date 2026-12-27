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
    w = q[(q.t > c - 20) & (q.t < c + 20)].sort_values('t')
    for (b, cam), g in w.groupby(['band', 'camera']):
        med = q[(q.band == b) & (q.camera == cam)].mag.median()
        g = g.assign(dm=g.mag - med)
        vals = ' '.join(f'{r.t-c:+.1f}:{r.dm:+.2f}' for r in g.itertuples() if abs(r.dm) > 0.08)
        print(f'{b} {cam}: {vals}')
