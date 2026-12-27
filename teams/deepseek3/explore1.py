import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
print('quality0 n', len(q))
print(q.groupby(['band', 'camera']).agg(n=('mag', 'size'), tmin=('t', 'min'), tmax=('t', 'max'),
      med=('mag', 'median'),
      mad=('mag', lambda x: 1.4826 * np.median(np.abs(x - np.median(x))))).to_string())
for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    deep = g[g.mag > med + 0.2]
    print('\n', b, c, 'med', round(med, 3), 'deep>0.2:', len(deep))
    print(deep[['t', 'mag', 'mag_err']].sort_values('t').to_string(index=False))
