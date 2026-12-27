import pandas as pd, numpy as np, json, glob
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
C = pd.read_csv('teams/deepseek4/edge_candidates.csv', dtype={'tic': str})
C = C[C.rep < 0.5]
for tic, g in C.groupby('tic'):
    r = info.loc[tic]
    print('\nTIC', tic, 'P', r.outer_lap_d, 'err', r.outer_lap_err)
    for _, d in g.sort_values('t').iterrows():
        vals = []
        for kind in ['lineup_a_btjd', 'lineup_b_btjd']:
            l = r[kind]; e = r[kind.replace('_btjd', '_err_d')]
            k = round((d.t - l) / r.outer_lap_d)
            dt = d.t - (l + k * r.outer_lap_d)
            se = np.sqrt(e * e + (k * r.outer_lap_err) ** 2)
            vals.append('%s offset %.2f d k=%d err %.1f (%.1f sig)' % (kind[-8:-5], dt, k, se, dt / se))
        print(' s%d t=%.3f dep=%.3f %s' % (d.sector, d.t, d.depth, ' | '.join(vals)))
