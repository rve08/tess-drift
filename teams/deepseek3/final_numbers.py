import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
P = 240.452
T0 = 2422.40
q['ph'] = ((q.t - T0) / P) % 1.0
q['dm'] = q.mag - q.groupby(['band', 'camera']).mag.transform('median')

# combine g cameras after per-camera normalisation
g = q[q.band == 'g'].copy()
g['w'] = 1.0 / g.mag_err**2
bins = np.arange(0, 1.0001, 0.01)
g['bin'] = pd.cut(g.ph, bins, labels=bins[:-1] + 0.005)
o = g.groupby('bin', observed=False).agg(n=('dm', 'size'), wmean=('dm', lambda x: np.nan),
                                        med=('dm', 'median'))
# weighted mean manually
wm = g.groupby('bin', observed=False).apply(lambda x: np.sum(x.dm * x.w) / np.sum(x.w), include_groups=False)
o['wmean'] = wm
print('g folded profile (bin, n, median dm, weighted mean dm)')
for b, r in o.iterrows():
    print(f'{b:.3f} {int(r.n):4d} {r.med:+.3f} {r.wmean:+.3f}')

# baseline level from 0.5-0.9: median of points
base = g[(g.ph > .5) & (g.ph < .9)].dm.median()
print('baseline median (0.5-0.9):', base)
# narrow integrated 'equivalent width'
narrow = g[(g.ph > .95) | (g.ph < .05)]
print('narrow ph .95-.05 n', len(narrow), 'median dm', narrow.dm.median(), 'max', narrow.dm.max())
deep = g[((g.ph > .95) | (g.ph < .04)) & (g.dm > 0.2)]
print('narrow deep n', len(deep), 'frac of cycle in these points approx', 0.09)

# average depth in the wide range in phase bins 0.25-0.45
for lo, hi in [(0.10, .2), (.2, .28), (.28, .42), (.42, .55), (.55, .9)]:
    x = g[(g.ph > lo) & (g.ph < hi)]
    print(f'phase {lo:.2f}-{hi:.2f}: n={len(x)} med={x.dm.median():+.3f} mean={x.dm.mean():+.3f}')

# per year depth in wide range using 2010.0 epoch approx
g['yr'] = (2010 + g.t / 365.25).astype(int)
print('\nwide depth (median phase .26-.42 minus median .50-.90) per year (g cameras combined):')
for yr, x in g.groupby('yr'):
    w = x[(x.ph > .26) & (x.ph < .42)].dm
    b = x[(x.ph > .5) & (x.ph < .90)].dm
    if len(w) > 3 and len(b) > 3:
        print(f'{yr}: nwide={len(w):3d} nbase={len(b):3d} wide={w.median():+.3f} base={b.median():+.3f} diff={w.median()-b.median():+.3f}')
