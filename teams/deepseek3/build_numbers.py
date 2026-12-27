import pandas as pd, numpy as np, json

# --- basic ASAS-SN numbers
p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['yr'] = 2010 + (q.bjd - 2455197.5) / 365.25
print('ASAS-SN q0:')
print(q.groupby(['band', 'camera']).agg(n=('mag', 'size'), yr_min=('yr', 'min'), yr_max=('yr', 'max'),
                                       med=('mag', 'median')).to_string())

# which camera sees 5785.19?
w = q[(q.bjd - 2455197.5 > 5780) & (q.bjd - 2455197.5 < 5790)]
print('\npoints around 5785:', w[['band', 'camera', 'bjd', 'mag', 'quality', 'detected']].to_string(index=False))

# T0 error
t = np.array([2420.94, 3145.49, 3625.79, 3864.03, 4345.91, 5068.35, 5785.19, 6031.53])
n = np.round((t - t[0]) / 240.62).astype(int)
A = np.vstack([np.ones(len(t)), n]).T
coef, *_ = np.linalg.lstsq(A, t, rcond=None)
res = t - A @ coef
s2 = np.sum(res**2) / (len(t) - 2)
cov = s2 * np.linalg.inv(A.T @ A)
print('\nfade ephemeris: T0=%.2f +- %.2f, P=%.3f +- %.3f, rms=%.2f' % (
    coef[0], np.sqrt(cov[0,0]), coef[1], np.sqrt(cov[1,1]), np.sqrt(np.mean(res**2))))
print('resid', np.round(res,2))

# --- neighbour epoch stats
D = 'teams/deepseek3/cache/epoch'
neigh = pd.read_csv('teams/deepseek3/cache/gaia_neighbours_72arcsec.csv')
print('\nepoch files:')
for sid in sorted(set(pd.read_csv(f'{D}/{f}').source_id.iloc[0] for f in __import__('os').listdir(D))):
    d = pd.read_csv(f'{D}/{sid}_EPOCH_PHOTOMETRY.csv')
    g = d[['g_obs_time','g_flux','g_flux_error']].dropna()
    r = g.g_flux / g.g_flux.median()
    G = neigh.loc[neigh.source_id == sid, 'phot_g_mean_mag']
    sep = neigh.loc[neigh.source_id == sid, 'sep']
    print(f'{sid} n={len(g):3d} G={G.iloc[0] if len(G) else None} sep={sep.iloc[0] if len(sep) else None} '
          f'std={r.std():.4f} min={r.min():.3f} max={r.max():.3f}')
