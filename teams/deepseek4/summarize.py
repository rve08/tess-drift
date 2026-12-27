import pandas as pd
d = pd.read_csv('teams/claude/chat2/third_star_eclipses.csv')
print(d.shape, d.columns.tolist())
print(d['searched_in_tess'].value_counts())
u = d[d['searched_in_tess'] == 'no']
print('unsearched', len(u))
print(u[['outer_lap_d','tilt_deg','tilt_err','tess_sectors','G','outer_lap_err','pair_lap_d']].describe().round(2).to_string())
print(u['orbit_type'].value_counts())
