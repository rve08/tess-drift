import numpy as np, pandas as pd, json, glob
Z0 = 2457936.875 - 2457000
nss = pd.read_csv('teams/deepseek4/all_candidate_nss.csv', dtype={'tic': str})
C = pd.read_csv('teams/deepseek4/cand_with_lineups.csv', dtype={'tic': str})


def conj(P, e, w, T):
    o = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
        o.append(T + ((E - e * np.sin(E) + np.pi) % (2 * np.pi) - np.pi) * P / 2 / np.pi)
    return np.array(o) + Z0

out = []
for tic in sorted(C.tic.unique()):
    dips = C[C.tic == tic]
    rows = nss[nss.tic == tic]
    print('\nTIC', tic, 'dips', len(dips), 'solutions', len(rows))
    for _, r in rows.iterrows():
        P, e, w, T = r.period, r.eccentricity, np.radians(r.arg_periastron), r.t_periastron
        if not np.isfinite([P, e, w, T]).all():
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
        nmatch = int(np.sum(offs < 1.0)); nmatch2 = int(np.sum(offs < 2.0))
        med = float(np.median(offs))
        print('  %-18s P %.4f +- %.4f e %.3f sig %.1f: match<1d %2d/%d med %.2f | %s' % (
            r.solution_type, P, r.period_error, e, r.significance, nmatch, len(dips), med,
            ' '.join('%.2f' % x for x in np.sort(offs)[:6])))
        out.append(dict(tic=tic, solution_type=r.solution_type, P=P, P_err=r.period_error, e=e, sig=r.significance,
                        nmatch1=nmatch, nmatch2=nmatch2, med_off=med, min_off=float(offs.min()), ndips=len(dips)))
pd.DataFrame(out).to_csv('teams/deepseek4/all_solution_matches.csv', index=False)
