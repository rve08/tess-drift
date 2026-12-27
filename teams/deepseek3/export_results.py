import pandas as pd, numpy as np
from pathlib import Path

OUT = Path('teams/deepseek3/second_disc_results')
OUT.mkdir(exist_ok=True)

# fold profile
p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
q['ph'] = ((q.t - 2422.40) / 240.452) % 1.0
q['dm'] = q.mag - q.groupby(['band', 'camera']).mag.transform('median')
g = q[q.band == 'g'].copy()
g['bin'] = pd.cut(g.ph, np.arange(0, 1.0001, 0.01), labels=np.arange(0, 1, 0.01) + 0.005)
o = g.groupby('bin', observed=False).agg(n=('dm', 'size'), median_dmag=('dm', 'median'),
                                         mean_dmag=('dm', 'mean'))
o.to_csv(OUT / 'asassn_g_fold_profile.csv')
print(o.head())

# neighbour epoch summary
D = Path('teams/deepseek3/cache/epoch')
neigh = pd.read_csv('teams/deepseek3/cache/gaia_neighbours_72arcsec.csv').set_index('source_id')
rows = []
for f in sorted(D.glob('*_EPOCH_PHOTOMETRY.csv')):
    d = pd.read_csv(f)
    sid = int(d.source_id.iloc[0])
    x = d[['g_obs_time', 'g_flux', 'g_flux_error']].dropna()
    r = x.g_flux / x.g_flux.median()
    rows.append(dict(source_id=sid, sep_arcsec=neigh.loc[sid, 'sep'] if sid in neigh.index else np.nan,
                     G=neigh.loc[sid, 'phot_g_mean_mag'] if sid in neigh.index else np.nan,
                     n=len(x), rel_std=r.std(), rel_min=r.min(), rel_max=r.max()))
pd.DataFrame(rows).to_csv(OUT / 'epoch_neighbour_summary.csv', index=False)

# Gaia target dip points
d = pd.read_csv(D / '427087807010098048_EPOCH_PHOTOMETRY.csv')
d['g_rel'] = d.g_flux / d.g_flux.median()
d['bp_rel'] = d.bp_flux / d.bp_flux.median()
d['rp_rel'] = d.rp_flux / d.rp_flux.median()
d.loc[d.g_rel < 0.95, ['g_obs_time', 'g_rel', 'bp_rel', 'rp_rel']].to_csv(
    OUT / 'gaia_target_fade_points.csv', index=False)

# copy event table
ev = pd.read_csv(OUT / 'narrow_events.csv') if (OUT / 'narrow_events.csv').exists() else None
print('done', list(OUT.glob('*')))
