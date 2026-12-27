import json, glob, os, sys, pandas as pd
TEAM = 'teams/deepseek4'
rows = []
dips = []
for f in glob.glob(os.path.join(TEAM, 'results', '*.json')):
    r = json.load(open(f))
    if r.get('group') != 'EDGE':
        continue
    for d in r.get('dips', []):
        d['group'] = r.get('group'); d['rank'] = r.get('rank')
        dips.append(d)
        if d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['depth'] >= 0.003 and d['rep'] < 0.5:
            rows.append(d)
D = pd.DataFrame(dips)
C = pd.DataFrame(rows)
D.to_csv(os.path.join(TEAM, 'edge_dips_all.csv'), index=False)
C.to_csv(os.path.join(TEAM, 'edge_candidates.csv'), index=False)
print('all dips', len(D), 'stars', D.tic.nunique() if len(D) else 0)
if len(C):
    print('candidate dips', len(C), 'stars', C.tic.nunique())
    g = C.groupby('tic').agg(rank=('rank', 'first'), n=('z', 'size'), zmax=('z', 'max'), dmax=('depth', 'max'),
                             tmin=('t', 'min'), tmax=('t', 'max'))
    g = g.sort_values('zmax', ascending=False)
    print(g.to_string())
    for tic in g.index[:25]:
        print('\nTIC', tic)
        print(C[C.tic == tic][['sector','t','L_h','depth','z','p_emp','rep','q','pair_mul']].sort_values('t').to_string(index=False))
else:
    print('no candidates')
print('\nstars with any dip', D.tic.nunique() if len(D) else 0)
