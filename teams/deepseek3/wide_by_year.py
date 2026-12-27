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
q['year'] = 2010 + (q.t - 0) / 365.25  # t=0 is 2010 Jan 1 (approx), t is days since JD2455197.5
# Actually t is days since 2010-01-01 (JD 2455197.5) -> year ~ 2010.0 + t/365.25
q['yr'] = (2010 + q.t / 365.25).astype(int)

# narrow (phase near 0) and wide (phase 0.25-0.45) and baseline 0.5-0.95
def depth(gg):
    n = gg[((gg.ph > .95) | (gg.ph < .05))]
    w = gg[(gg.ph > .26) & (gg.ph < .42)]
    b = gg[(gg.ph > .50) & (gg.ph < .90)]
    return len(gg), n.dm.median() if len(n) else np.nan, w.dm.median() if len(w) else np.nan, b.dm.median() if len(b) else np.nan

print('per camera/year: n, narrow_med, wide_med, baseline_med')
for (b, c), g in q.groupby(['band', 'camera']):
    print('\n', b, c)
    for yr, gg in g.groupby('yr'):
        n, nm, wm, bm = depth(gg)
        print(f'  {yr} n={n:4d} narrow={nm:+.3f} wide={wm:+.3f} base={bm:+.3f} wide-base={wm-bm:+.3f}')

# pooled g cameras per "season" (2018-2027) and V 2014-2020
print('\npooled by 2-year bins (relative to camera medians):')
q['per'] = (q.yr // 2) * 2
for (b, per), g in q.groupby(['band', 'per']):
    n, nm, wm, bm = depth(g)
    print(f'{b} {per}-{per+1} n={n:4d} narrow={nm:+.3f} wide={wm:+.3f} base={bm:+.3f} wide-base={wm-bm:+.3f}')

# wide feature binned phase by year (g only, combined)
g = q[q.band == 'g'].copy()
print('\ng binned phase 0.25-0.45 every 0.02 by 2-year bin:')
g['bin'] = pd.cut(g.ph, np.arange(.25, .451, .02), labels=np.arange(.25, .45, .02) + .01)
g['per'] = (g.yr // 2) * 2
o = g.groupby(['per', 'bin'], observed=True).dm.median().unstack(0)
print(o.round(2).to_string())
