import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
P = 241.20175458484377
T0 = -75.37711485833071
q['ph'] = ((q.t - T0) / P) % 1
for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.assign(rel=g.mag - med)
    g['bin'] = pd.cut(g.ph, np.arange(0, 1.0001, 0.025), labels=np.arange(0, 1, 0.025) + 0.0125)
    out = g.groupby('bin', observed=False).agg(n=('rel', 'size'), med=('rel', 'median'))
    print('===', b, c, 'med', round(med, 3), 'n', len(g))
    print(' '.join(f'{int(r.n)}:{r.med:+.2f}' if np.isfinite(r.med) else f'{int(r.n)}:nan' for r in out.itertuples()))
