import pandas as pd, numpy as np

P = 241.20175458484377
T0 = -75.37711485833071
p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
q['ph'] = ((q.t - T0) / P) % 1

allrows = []
for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.sort_values('t').copy()
    g['dm'] = g.mag - med
    # narrow-dip window
    w = g[(g.ph > 0.30) & (g.ph < 0.42) & (g.dm > 0.12)].copy()
    # cluster in time
    w['cl'] = (w.t.diff().fillna(999) > 12).cumsum()
    print(f'\n{b} {c}: narrow-window deep points, {len(w)} pts in {w.cl.nunique()} clusters')
    for cid, gg in w.groupby('cl'):
        # representative time = weighted by dm (as a rough flux deficit); use midpoint
        # also gaussian fit
        t0 = gg.t.mean()
        print(f'  n={len(gg):2d} t {gg.t.min():8.2f}-{gg.t.max():8.2f} mid={0.5*(gg.t.min()+gg.t.max()):8.2f} '
              f'mean={t0:8.2f} maxdm={gg.dm.max():.2f} meddm={gg.dm.median():.2f} '
              f'ph={((0.5*(gg.t.min()+gg.t.max())-T0)/P)%1:.4f}')

# all-camera combined (g only) clusters
g = q[q.band == 'g'].copy()
# combined median
gg = g.groupby(['band', 'camera']).mag.transform('median')
g['dm'] = g.mag - gg
w = g[(g.ph > 0.30) & (g.ph < 0.42) & (g.dm > 0.12)].sort_values('t')
w['cl'] = (w.t.diff().fillna(999) > 12).cumsum()
print('\n=== combined g cameras narrow clusters')
for cid, cc in w.groupby('cl'):
    print(f'  n={len(cc):2d} t {cc.t.min():8.2f}-{cc.t.max():8.2f} mid={0.5*(cc.t.min()+cc.t.max()):8.2f} '
          f'mean={cc.t.mean():8.2f} maxdm={cc.dm.max():.2f} cameras={sorted(cc.camera.unique())}')
