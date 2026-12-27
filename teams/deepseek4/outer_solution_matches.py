import numpy as np, pandas as pd
Z0 = 2457936.875 - 2457000
nss = pd.read_csv('teams/deepseek4/all_candidate_nss.csv', dtype={'tic': str})
C = pd.read_csv('teams/deepseek4/cand_with_lineups.csv', dtype={'tic': str})
info = pd.read_csv('teams/deepseek4/star_info.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info[info.group == 'EDGE'].set_index('tic')


def conj(P, e, w, T):
    o = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
        o.append(T + ((E - e * np.sin(E) + np.pi) % (2 * np.pi) - np.pi) * P / 2 / np.pi)
    return np.array(o) + Z0


rows = []
for tic, dips in C.groupby('tic'):
    if tic not in info.index:
        continue
    Ppair = float(info.loc[tic, 'pair_lap_d'])
    for _, r in nss[nss.tic == tic].iterrows():
        P, e, w, T = r.period, r.eccentricity, np.radians(r.arg_periastron), r.t_periastron
        if not np.isfinite([P, e, w, T]).all() or P <= 4.5 * Ppair:
            continue
        ca = conj(P, e, w, T)
        offs = []
        for _, d in dips.iterrows():
            best = np.inf
            for k in (0, 1):
                n = round((d.t - ca[k]) / P)
                best = min(best, abs(d.t - (ca[k] + n * P)))
            offs.append(best)
        offs = np.array(offs)
        rows.append(dict(tic=tic, solution=r.solution_type, P=P, Pe=r.period_error, e=e, sig=r.significance,
                         ndips=len(dips), nmatch1=int((offs < 1.0).sum()), nmatch2=int((offs < 2.0).sum()),
                         min_off=float(offs.min()), med_off=float(np.median(offs)),
                         rank=int(info.loc[tic, 'rank'])))
D = pd.DataFrame(rows)
D.to_csv('teams/deepseek4/outer_solution_matches.csv', index=False)
print('outer solutions', len(D), 'stars', D.tic.nunique())
good = D[(D.nmatch2 > 0) | (D.min_off < 3.0)].sort_values(['nmatch2', 'min_off'], ascending=[False, True])
print(good.to_string(index=False))
