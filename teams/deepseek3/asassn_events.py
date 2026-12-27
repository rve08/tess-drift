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

for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.sort_values('t').copy()
    g['dm'] = g.mag - med
    print(f'\n===== {b} {c} med={med:.3f} n={len(g)}')
    # time clusters of all points, then report those containing phase 0.30-0.40 data
    dt = g.t.diff().fillna(999)
    g['cl'] = (dt > 60).cumsum()
    for cid, gg in g.groupby('cl'):
        ph = gg.ph.values
        # circular distance to 0.345
        near = np.min(np.abs(((ph - 0.345 + 0.5) % 1) - 0.5)) < 0.08
        if near and gg.dm.max() > 0.12:
            print(f'  cluster t {gg.t.min():8.2f}-{gg.t.max():8.2f} n={len(gg):3d} '
                  f'ph {ph.min():.3f}-{ph.max():.3f} maxdm={gg.dm.max():+.2f} '
                  f'ndeep={int((gg.dm>0.12).sum())}')
            print(gg[['t', 'ph', 'mag', 'dm', 'mag_err']].to_string(index=False))
