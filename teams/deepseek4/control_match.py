import json, pandas as pd, numpy as np, glob, os
TEAM = 'teams/deepseek4'
ref = pd.DataFrame(json.load(open('teams/claude/chat2/data/third_star_dips.json')))
ref['tic'] = ref.tic.astype(str)
ctl = pd.read_csv(os.path.join(TEAM, 'controls.csv'), dtype=str)
rows = []
for tic in ctl.tic:
    f = os.path.join(TEAM, 'results', f'{tic}.json')
    if not os.path.exists(f):
        continue
    r = json.load(open(f))
    if r.get('fail'):
        print(tic, 'FAIL', r['fail']); continue
    mine = pd.DataFrame(r.get('dips', []))
    rr = ref[(ref.tic == tic) & (ref.d >= 0.005)]
    nmatch = nfull = 0
    matched = []
    for _, q in rr.iterrows():
        if len(mine) == 0:
            continue
        k = (abs(mine.t - q.t) < 0.6) & (mine.depth > 0.4 * q.d) & (mine.depth < 2.5 * q.d)
        if k.any():
            nmatch += 1
            d = mine[k].sort_values('z', ascending=False).iloc[0]
            full = (d.z >= 6 and d.p_emp is not None and d.p_emp <= 0.01 and d.depth >= 0.003 and d.rep < 0.5)
            nfull += int(full)
            matched.append((round(float(q.t), 2), round(float(q.d), 3), round(float(d.depth), 3), round(float(d.z), 1), bool(full)))
    # candidates after full rule
    cam = mine[(mine.z >= 6) & (mine.p_emp <= 0.01) & (mine.depth >= 0.003) & (mine.rep < 0.5)] if len(mine) else mine
    print(tic, 'ref deep', len(rr), 'matched', nmatch, 'fullcand-matched', nfull, 'our full cand', len(cam), matched[:6])
    rows.append(dict(tic=tic, n_ref=len(rr), matched=nmatch, matched_full=nfull, n_our_cand=len(cam)))
pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'control_match_summary.csv'), index=False)
print('stars with >=1 ref deep matched:', sum(x['matched'] > 0 for x in rows), 'of', len(rows))
print('stars with >=1 full candidate matching ref:', sum(x['matched_full'] > 0 for x in rows), 'of', len(rows))
print('ref deep dips matched:', sum(x['matched'] for x in rows), 'of', sum(x['n_ref'] for x in rows))
