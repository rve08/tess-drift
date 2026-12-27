import json, glob, pandas as pd, numpy as np
rows = []; dips = []
for f in glob.glob('teams/deepseek4/results/*.json'):
    r = json.load(open(f))
    if r.get('group') != 'FAR':
        continue
    ds = r.get('dips', [])
    cand = [d for d in ds if d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['depth'] >= 0.003 and d['rep'] < 0.5]
    rows.append(dict(tic=r['tic'], fail=r.get('fail'), nsec=r.get('nsec'), ndips=len(ds), ncand=len(cand),
                     zmax=max([d['z'] for d in cand], default=np.nan)))
    for d in cand:
        d = dict(d); d['tic'] = r['tic']; dips.append(d)
D = pd.DataFrame(rows)
D.to_csv('teams/deepseek4/far_summary.csv', index=False)
C = pd.DataFrame(dips)
if len(C): C.to_csv('teams/deepseek4/far_candidates.csv', index=False)
print('FAR stars', len(D), 'with light', D.fail.isna().sum(), 'fails', D.fail.notna().sum())
print('stars with any clean dip', (D.ndips > 0).sum(), 'stars with full-rule candidate dips', (D.ncand > 0).sum(), 'total candidate dips', D.ncand.sum())
print(D[D.ncand > 0].sort_values('zmax', ascending=False).to_string(index=False))
if len(C):
    print(C.sort_values('z', ascending=False)[['tic','sector','t','L_h','depth','z','p_emp','rep','q']].head(30).to_string(index=False))
