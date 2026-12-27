import json
import numpy as np
import pandas as pd

# ranked EDGE unsearched stars
r = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
r['tic'] = r['tic'].str.replace(r'\.0$', '', regex=True)
r = r[['tic', 'ra', 'dec', 'pair_lap_d', 'outer_lap_d', 'outer_lap_err', 'G', 'tilt_deg', 'tilt_err', 'tess_sectors', 'rank']].copy()
r['group'] = 'EDGE'
r['rank'] = pd.to_numeric(r['rank'])

# controls from claude2 table
c = pd.read_csv('teams/claude/chat2/third_star_eclipses.csv', dtype={'tic': str})
c['tic'] = c['tic'].str.replace(r'\.0$', '', regex=True)
ctl = pd.read_csv('teams/deepseek4/controls.csv', dtype={'tic': str})
ctl['tic'] = ctl['tic'].str.replace(r'\.0$', '', regex=True)
cm = ctl.merge(c[['tic', 'ra', 'dec', 'pair_lap_d', 'outer_lap_d', 'outer_lap_err', 'G', 'tilt_deg', 'tilt_err', 'tess_sectors']], on='tic', how='left')
cm['group'] = 'control'
# missing controls from Gaia query
g = pd.read_csv('teams/deepseek4/gaia_far_controls.csv', dtype={'source_id': str, 'tic_windows': str})
missing = g[g.group == 'control_missing'].copy()
gmax = missing.sort_values('period', ascending=False).drop_duplicates('tic_windows')
gm = pd.DataFrame({'tic': gmax.tic_windows.str.replace(r'\.0$', '', regex=True), 'ra': gmax.ra, 'dec': gmax.dec,
                   'pair_lap_d': 1.0 / gmax.frequency, 'outer_lap_d': gmax.period, 'outer_lap_err': gmax.period_error,
                   'G': gmax.phot_g_mean_mag, 'tilt_deg': gmax.inclination, 'tilt_err': gmax.inclination_error,
                   'tess_sectors': np.nan, 'group': 'control'})
cm = cm.fillna(-1)
# fill missing controls from gm
for i, row in gm.iterrows():
    k = cm['tic'] == row['tic']
    for col in ['ra', 'dec', 'pair_lap_d', 'outer_lap_d', 'outer_lap_err', 'G', 'tilt_deg', 'tilt_err']:
        cm.loc[k, col] = row[col]
    cm.loc[k, 'group'] = 'control'
cm['rank'] = np.nan
cm = cm.dropna(subset=['pair_lap_d'])
# Extra control 270848701 is in the NO_TILT windows and not in table: add if missing
print('controls with coords/pair:', cm.dropna(subset=['ra', 'dec']).tic.nunique(), 'of', len(ctl))

# FAR controls (100 picked source ids)
far = g[g.group == 'FAR'].copy()
far = far.sort_values('period', ascending=False).drop_duplicates('source_id')
fm = pd.DataFrame({'gaia_dr4': far.source_id, 'tic': far.tic_windows.astype(str).str.replace(r'\.0$', '', regex=True),
                   'ra': far.ra, 'dec': far.dec, 'pair_lap_d': 1.0 / far.frequency, 'outer_lap_d': far.period,
                   'outer_lap_err': far.period_error, 'G': far.phot_g_mean_mag, 'tilt_deg': far.inclination,
                   'tilt_err': far.inclination_error})
fm['group'] = 'FAR'
fm['rank'] = np.nan
print('FAR rows', len(fm), 'unique tics', fm.tic.nunique())
allr = pd.concat([r, cm, fm], ignore_index=True, sort=False)
allr = allr.drop_duplicates(['tic', 'group']).reset_index(drop=True)
allr.to_csv('teams/deepseek4/star_info.csv', index=False)
print(allr.group.value_counts().to_string())
print(allr[allr.group == 'control'][['tic', 'ra', 'dec', 'pair_lap_d', 'outer_lap_d', 'G']].to_string(index=False))
