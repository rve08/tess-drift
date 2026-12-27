import pandas as pd, numpy as np
from pathlib import Path

P = 241.20175458484377
T0 = -75.37711485833071
D = Path('teams/deepseek3/cache/epoch')
files = sorted(D.glob('*_EPOCH_PHOTOMETRY.csv'))
print('files', len(files))
rows = []
for f in files:
    d = pd.read_csv(f)
    sid = str(d.source_id.iloc[0])
    g = d[['g_obs_time', 'g_flux', 'g_flux_error', 'bp_flux', 'rp_flux']].copy()
    g['rel'] = g.g_flux / np.median(g.g_flux.dropna())
    g['ph'] = ((g.g_obs_time - T0) / P) % 1
    rows.append((sid, len(g), g.g_obs_time.min(), g.g_obs_time.max(),
                 g.rel.min(), g.rel.median(), g.rel.std(),
                 g.loc[g.rel.idxmin(), 'ph'], g.loc[g.rel.idxmin(), 'g_obs_time']))
print(pd.DataFrame(rows, columns=['sid', 'n', 'tmin', 'tmax', 'relmin', 'relmed', 'relstd', 'ph_min', 't_min']).to_string(index=False))

target = pd.read_csv(D / '427087807010098048_EPOCH_PHOTOMETRY.csv')
target['rel'] = target.g_flux / target.g_flux.median()
target['ph'] = ((target.g_obs_time - T0) / P) % 1
deep = target[target.rel < 0.9].sort_values('g_obs_time')
print('\ntarget deep points (rel<0.9):')
print(deep[['g_obs_time', 'g_flux', 'rel', 'ph', 'bp_flux', 'rp_flux']].to_string(index=False))

# For the brightest neighbours, show their points in the same narrow phase window and the broad one
for f in files:
    d = pd.read_csv(f)
    sid = str(d.source_id.iloc[0])
    if sid == '427087807010098048':
        continue
    g = d[['g_obs_time', 'g_flux', 'g_flux_error', 'bp_flux', 'rp_flux']].copy()
    g['rel'] = g.g_flux / np.median(g.g_flux.dropna())
    g['ph'] = ((g.g_obs_time - T0) / P) % 1
    narrow = g[(g.ph > .30) & (g.ph < .39)]
    broad = g[(g.ph > .64) & (g.ph < .84)]
    print(f'\n{sid} n={len(g)} relmin={g.rel.min():.3f} narrow n={len(narrow)}: ' +
          (str(np.round(narrow.rel.values, 3)) if len(narrow) else '') +
          f' broad n={len(broad)}: ' + (str(np.round(broad.rel.values, 3)) if len(broad) else ''))
    if len(narrow):
        print(narrow[['g_obs_time', 'rel', 'ph']].to_string(index=False))
