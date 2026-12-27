import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5

v = q[q.band == 'V']; g = q[q.band == 'g']
print('V range', v.t.min(), v.t.max(), 'g range', g.t.min(), g.t.max())
print('V n', len(v), 'g n', len(g))

# nearest g observations to each V event center
for c in [2420.94, 3145.49]:
    near = g[(g.t > c - 3) & (g.t < c + 3)]
    print('\nnear V event', c, 'g points:', len(near))
    if len(near):
        print(near[['t', 'mag', 'camera']].to_string(index=False))

# times in overlap where both V and g have data within 1 d
vs = v[['t', 'mag']].sort_values('t')
gs = g[['t', 'mag', 'camera']].sort_values('t')
# for each V point find nearest g
v2 = v.sort_values('t').copy()
g2 = g.sort_values('t')
t = g2.t.values
idx = np.searchsorted(t, v2.t.values)
j = np.clip(idx - 1, 0, len(t) - 1)
k = np.clip(idx, 0, len(t) - 1)
dt0 = np.abs(t[j] - v2.t.values); dt1 = np.abs(t[k] - v2.t.values)
dt = np.where(dt0 < dt1, t[j] - v2.t.values, t[k] - v2.t.values)
best = np.where(dt0 < dt1, j, k)
v2['dt'] = dt
v2['g_t'] = t[best]; v2['g_mag'] = g2.mag.values[best]; v2['g_cam'] = g2.camera.values[best]
close = v2[v2.dt.abs() < 1.0]
print('\nV points with g within 1 d:', len(close))
if len(close):
    print(close[['t', 'mag', 'g_mag', 'dt', 'g_cam']].head(40).to_string(index=False))
