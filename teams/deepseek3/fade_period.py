import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
# combined g cameras, normalized to own median
g = q[q.band == 'g'].copy()
g['dm'] = g.mag - g.groupby('camera').mag.transform('median')
# cluster all narrow-window deep points
P0, T0 = 240.62, 2421.70
g['ph'] = ((g.t - T0) / P0) % 1
w = g[((g.ph > .95) | (g.ph < .06)) & (g.dm > 0.15)].sort_values('t').copy()
w['cl'] = (w.t.diff().fillna(999) > 20).cumsum()
rows = []
for cid, gg in w.groupby('cl'):
    wt = np.clip(gg.dm, 0, None)
    tc = np.average(gg.t, weights=wt)
    # narrow range around centroid: only points within 8 d to avoid the wide feature
    gg2 = gg[np.abs(gg.t - tc) < 12]
    tc2 = np.average(gg2.t, weights=np.clip(gg2.dm, 0, None))
    rows.append(dict(n=len(gg), tmin=gg.t.min(), tmax=gg.t.max(), t_centroid=tc2,
                     maxdm=gg.dm.max(), ndeep=len(gg)))
ev = pd.DataFrame(rows)
print(ev.to_string(index=False))

# assign cycle numbers from 2420-ish
ev['n'] = np.round((ev.t_centroid - ev.t_centroid.iloc[0]) / P0).astype(int)
print('\ncycles:', ev.n.tolist())

# linear fit
A = np.vstack([np.ones(len(ev)), ev.n.values]).T
coef, resid, rank, sv = np.linalg.lstsq(A, ev.t_centroid.values, rcond=None)
fit = A @ coef
res = ev.t_centroid.values - fit
print('fit T0, P:', coef)
print('resid', np.round(res, 2), 'rms', np.sqrt(np.mean(res**2)))
dof = len(ev) - 2
s2 = np.sum(res**2) / dof
cov = s2 * np.linalg.inv(A.T @ A)
print('sigma_P (formal, from scatter):', np.sqrt(cov[1, 1]))

# bootstrap over events
rng = np.random.default_rng(1)
bs = []
for _ in range(2000):
    idx = rng.integers(0, len(ev), len(ev))
    Ab = A[idx]; yb = ev.t_centroid.values[idx]
    cb, *_ = np.linalg.lstsq(Ab, yb, rcond=None)
    bs.append(cb[1])
print('bootstrap P mean/std:', np.mean(bs), np.std(bs), 'percentiles', np.percentile(bs, [2.5, 97.5]))

# Also include a variant: use all deep clusters from g and V with period guess etc.
print('\nGaia period 241.2018 +- 1.1706 -> difference from fade fit',
      241.2018 - coef[1], 'sigma', 1.1706)

ev.to_csv('teams/deepseek3/second_disc_results/narrow_events.csv', index=False)
