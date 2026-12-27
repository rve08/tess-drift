import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P = 241.20175458484377
T0 = -75.37711485833071
p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
q['ph'] = ((q.t - T0) / P) % 1.0

fig, axes = plt.subplots(3, 2, figsize=(16, 15))
for i, ((band, cam), g) in enumerate(q.groupby(['band', 'camera'])):
    ax = axes[i // 2, i % 2]
    ax.errorbar(g.t, g.mag, yerr=g.mag_err, fmt='.', ms=2, lw=0.5, alpha=.5)
    ax.invert_yaxis()
    ax.set_title(f'{band} {cam}  n={len(g)}')
    ax.set_xlabel('days since 2010 (BJD-2455197.5)')
ax = axes[2, 1]
for (band, cam), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    ax.scatter(g.ph, g.mag - med, s=3, alpha=.5, label=f'{band} {cam}')
ax.invert_yaxis(); ax.legend(); ax.set_title('folded on Gaia P=241.2, T0=-75.377 + noise offsets'); ax.set_xlabel('phase')
plt.tight_layout(); plt.savefig('teams/deepseek3/second_disc_results/asassn_raw_and_phase.png', dpi=110)
print('saved fig')

# binned phase curve per camera
bins = np.arange(0, 1.0001, 0.02)
for (band, cam), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.assign(rel=g.mag - med)
    grp = g.groupby(pd.cut(g.ph, bins, labels=bins[:-1] + 0.01))
    print('\n', band, cam)
    print(grp.agg(n=('rel', 'size'), med=('rel', 'median'), mean=('rel', 'mean')).to_string())
