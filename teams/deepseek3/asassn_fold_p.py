import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5

P = 240.62
T0 = 2421.7   # narrow eclipse center epoch from linear fit above
q['ph'] = ((q.t - T0) / P) % 1

for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.assign(dm=g.mag - med)
    g['bin'] = pd.cut(g.ph, np.arange(0, 1.0001, 0.02), labels=np.arange(0, 1, 0.02) + 0.01)
    o = g.groupby('bin', observed=False).agg(n=('dm', 'size'), med=('dm', 'median'), mean=('dm', 'mean'))
    print(f'\n=== {b} {c} med={med:.3f}')
    for i in range(0, 50, 10):
        print(' '.join(f'{r.Index:.2f}({int(r.n)}):{r.med:+.2f}' for r in o.iloc[i:i+10].itertuples()))

# wide feature stats: 0.25-0.45 and baseline 0.85-1.0,0.0-0.05
for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    dm = g.mag - med
    wide = dm[(g.ph > .45) & (g.ph < .80)]
    base = dm[(g.ph > .85) | (g.ph < .10)]
    print(b, c, 'wide n', len(wide), 'med', round(wide.median(), 3), 'base med', round(base.median(), 3),
          'difference', round(wide.median() - base.median(), 3))
