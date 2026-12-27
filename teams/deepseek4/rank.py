import pandas as pd
import numpy as np
src = 'teams/claude/chat2/third_star_eclipses.csv'
d = pd.read_csv(src)
u = d[d['searched_in_tess'] == 'no'].copy()
keys = [('outer_lap_d', +1), ('tilt_err', +1), ('tess_sectors', -1), ('G', +1)]
score = np.zeros(len(u))
for col, sign in keys:
    score += (sign * u[col]).rank(method='average', pct=True).to_numpy()
u['chance_score'] = score
u = u.sort_values(['chance_score', 'G', 'tic'], kind='mergesort').reset_index(drop=True)
u['rank'] = np.arange(1, len(u) + 1)
out = 'teams/deepseek4/unsearched_ranked.csv'
u.to_csv(out, index=False)
print(u[['rank','tic','gaia_dr4','G','outer_lap_d','outer_lap_err','pair_lap_d','tilt_deg','tilt_err','tess_sectors','chance_score']].head(15).to_string(index=False))
print('\nquantiles top200:')
print(u.head(200)[['G','outer_lap_d','tilt_err','tess_sectors']].describe().round(2).to_string())
print('\nbest 200 overlap with searched_in_tess yes:', 0)
print(u.head(200)[['tic','G','outer_lap_d','tilt_err','tess_sectors']].to_string(index=False))
