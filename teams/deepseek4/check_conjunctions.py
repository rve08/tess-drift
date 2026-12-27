import numpy as np, pandas as pd
Z0 = 2457936.875 - 2457000
orb = pd.read_csv('teams/deepseek4/candidate_orbits.csv', dtype={'tic': str})
C = pd.read_csv('teams/deepseek4/edge_candidates.csv', dtype={'tic': str})
C = C[C.rep < 0.5].copy()


def conj(P, e, w, T):
    o = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
        o.append(T + ((E - e * np.sin(E) + np.pi) % (2 * np.pi) - np.pi) * P / 2 / np.pi)
    return o

for tic, g in C.groupby('tic'):
    r = orb[orb.tic == tic].iloc[0]
    P = r.period; e = r.eccentricity; w = np.radians(r.arg_periastron); T = r.t_periastron
    ca = np.array(conj(P, e, w, T)) + Z0
    print('\nTIC', tic, 'P %.2f e %.3f w %.1f Ppair %.4f' % (P, e, r.arg_periastron, 1 / r.frequency))
    for _, d in g.sort_values('t').iterrows():
        out = []
        for k in (0, 1):
            n = round((d.t - ca[k]) / P)
            pred = ca[k] + n * P
            out.append('kind%d off %+.2f d (n=%d)' % (k, d.t - pred, n))
        print('  s%3d t %8.3f dep %.3f L %.1fh  %s' % (d.sector, d.t, d.depth, d.L_h, ' | '.join(out)))
    print('  eclipses inner: phase %.3f %.3f' % (r.derived_primary_ecl_phase, r.derived_secondary_ecl_phase))
