import os, sys, glob, json
import numpy as np, pandas as pd
TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, TEAM)
import search_lib

info = pd.read_csv(os.path.join(TEAM, 'star_info.csv'), dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info[info.group == 'EDGE'].set_index('tic')
# clean searched stars (no clean dips in the frozen-threshold rerun), rank<=200, at least 4 sectors
cand = []
for f in glob.glob(os.path.join(TEAM, 'results', '*.json')):
    r = json.load(open(f))
    if r.get('group') != 'EDGE' or r.get('rank') is None or r['rank'] > 200:
        continue
    if r.get('nsec', 0) >= 4 and len(r.get('dips', [])) == 0:
        cand.append((r['rank'], r['tic']))
cand = sorted(cand)
print('clean candidate stars', len(cand))
stars = cand[:10]
rng = np.random.default_rng(12345)
rows = []
for rank, tic in stars:
    P0 = float(info.loc[tic, 'pair_lap_d'])
    S = search_lib.load_star(tic)
    usable = [i for i, x in enumerate(S) if x['t'][-1] - x['t'][0] > 2.0 and len(x['t']) > 200]
    if len(usable) < 1:
        continue
    for k in range(2):
        # choose a sector with enough data span
        idx = int(rng.choice(usable))
        sec = S[idx]
        t = sec['t']
        Lh = float(rng.uniform(2.0, 24.0))
        L = Lh / 24.0
        dep = float(rng.uniform(0.003, 0.05))
        # choose a time with enough coverage on both sides over +-L/2 inside the sector (avoid gaps)
        ok = False
        for _ in range(500):
            tc = float(rng.uniform(t[0] + L, t[-1] - L))
            inn = abs(t - tc) < L / 2
            if inn.sum() >= 6:
                # make sure the actual time span covered is no more than 1.2 L
                if t[inn].max() - t[inn].min() > 0.9 * L and np.ptp(t) > 3 * L:
                    ok = True; break
        if not ok:
            continue
        S2 = [dict(x) for x in S]
        f = S2[idx]['flux'].copy()
        x = (t - tc) / L
        shape = (np.abs(x) < 0.5).astype(float)
        f = f * (1.0 - dep * shape)
        S2[idx]['flux'] = f
        r = search_lib.find_dips(tic, S2, P0, seed=777 + k)
        found = None
        for d in r.get('dips', []):
            if abs(d['t'] - tc) <= max(0.35, L) and d['depth'] >= 0.5 * dep:
                if d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['rep'] < 0.5:
                    found = d; break
        if found is None:
            # nearest dip after search for diagnostics
            near = min(r.get('dips', []), key=lambda d: abs(d['t'] - tc)) if r.get('dips') else None
        else:
            near = found
        rows.append(dict(rank=rank, tic=tic, sector=int(sec['sector']), t_inj=tc, depth_inj=dep, L_h=Lh,
                         found=bool(found), t_rec=(near['t'] if near else np.nan),
                         depth_rec=(near['depth'] if near else np.nan), z_rec=(near['z'] if near else np.nan),
                         p_rec=(near['p_emp'] if near else np.nan), ndips=len(r.get('dips', []))))
        print('inj', tic, 's', sec['sector'], 't %.3f depth %.3f L %.1fh -> found %s nearest offset %.2f d z %.1f ndips %d' % (
            tc, dep, Lh, bool(found), (near['t'] - tc if near else np.nan), (near['z'] if near else np.nan), len(r.get('dips', []))), flush=True)
pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'injection_results.csv'), index=False)
print('TOTAL', len(rows), 'found', sum(r['found'] for r in rows))
print(pd.DataFrame(rows).groupby(pd.cut(pd.DataFrame(rows).depth_inj, [0, 0.005, 0.01, 0.05])).found.agg(['sum', 'count']).to_string())
