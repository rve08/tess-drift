import pandas as pd, numpy as np, json

tic = '458740670'
P = 6.262763
c0 = 0.265
p = f'teams/deepseek3/cache/five_laps/{tic}/asassn_lc.csv'
lines = open(p, encoding='utf8').read().splitlines(); h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h); q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0) & np.isfinite(df.mag_err)].copy()
q['t'] = q.bjd - 2457000.0
q['dm'] = q.mag - q.groupby(['band', 'camera']).mag.transform('median')
t0 = c0 * P
n = np.floor((q.t - t0) / P).astype(int)
q['n'] = n; q['dt'] = q.t - (t0 + n * P)
inwind = q[np.abs(q.dt) < 0.15]
print('ASAS-SN points within +-0.15 d of predicted primary A:', len(inwind), 'of', len(q))
cnt = inwind.groupby('n').size()
print('eclipses sampled:', len(cnt), 'of', (q.n.max() - q.n.min() + 1))
print(cnt.value_counts().sort_index().head(10))
print('n per sampled', cnt.describe())
# roughly how many would we expect randomly: fraction 0.3/6.26=4.8%
# for each eclipse, weighted centroid time using base - dm? use dm (fainter positive)
rows = []
for nn, g in inwind.groupby('n'):
    # simple centroid: weight = dm (positive in eclipse), approximate baseline 0
    w = np.clip(g.dm, 0, None).values
    if w.sum() <= 0:
        continue
    rows.append(dict(n=nn, t=(t0 + nn * P), tc=(np.sum(g.t * w) / w.sum()), npts=len(g), wsum=w.sum(), mean_dm=g.dm.mean()))
rr = pd.DataFrame(rows)
print(rr.head(20).to_string(index=False))
print('ntimes', len(rr))
