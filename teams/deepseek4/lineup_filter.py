import json, glob, pandas as pd, numpy as np
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
rows = []
for f in glob.glob('teams/deepseek4/results/*.json'):
    r = json.load(open(f))
    if r.get('group') != 'EDGE':
        continue
    for d in r.get('dips', []):
        if not (d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['depth'] >= 0.003 and d['rep'] < 0.5):
            continue
        tic = str(r['tic'])
        if tic not in info.index:
            continue
        rr = info.loc[tic]
        best = None
        for kind in ['a', 'b']:
            l = rr[f'lineup_{kind}_btjd']; e = rr[f'lineup_{kind}_err_d']
            k = round((d['t'] - l) / rr.outer_lap_d)
            off = d['t'] - (l + k * rr.outer_lap_d)
            sig = np.sqrt(e * e + (k * rr.outer_lap_err) ** 2)
            val = off / sig
            if best is None or abs(val) < abs(best[0]):
                best = (val, off, sig, kind, k)
        d2 = dict(d); d2.update(tic=tic, rank=rr['rank'], zlap=best[0], off=best[1], sigd=best[2], kind=best[3], k=best[4])
        rows.append(d2)
C = pd.DataFrame(rows)
C.to_csv('teams/deepseek4/cand_with_lineups.csv', index=False)
if len(C):
    g = C.groupby('tic').agg(rank=('rank', 'first'), n=('z', 'size'), zmax=('z', 'max'), min_abs_z=('zlap', lambda x: min(abs(x))),
                             ds=('depth', 'max'), tmin=('t', 'min'), tmax=('t', 'max')).sort_values('min_abs_z')
    print('stars', len(g), 'dips', len(C))
    print(g.to_string())
    print('\nDips with |offset|/err <= 2.5:')
    print(C[abs(C.zlap) <= 2.5][['tic', 'rank', 'sector', 't', 'L_h', 'depth', 'z', 'p_emp', 'rep', 'zlap', 'off', 'sigd', 'kind', 'k']].sort_values(['tic', 't']).to_string(index=False))
