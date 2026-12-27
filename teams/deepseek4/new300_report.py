import pandas as pd
C = pd.read_csv('teams/deepseek4/cand_with_lineups.csv', dtype={'tic': str})
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
slow = pd.read_csv('teams/claude/chat2/data/third_star_slow_eclipsers.csv', dtype={'tic': str})
sl = set(slow.tic.astype(str))
new = sorted(set(C[C['rank'] > 200].tic))
print('new tics', len(new))
cols = ['rank', 'G', 'outer_lap_d', 'outer_lap_err', 'pair_lap_d', 'tilt_deg', 'tilt_err', 'tess_sectors', 'lineup_a_btjd', 'lineup_a_err_d', 'lineup_b_btjd', 'lineup_b_err_d']
print(info.loc[new, cols].to_string())
for tic in new:
    g = C[C.tic == tic]
    print('\nTIC', tic, 'rank', int(g['rank'].iloc[0]), 'slow?', tic in sl)
    print(g[['sector','t','L_h','depth','z','p_emp','rep','zlap','off','sigd','kind','k']].sort_values('t').to_string(index=False))
