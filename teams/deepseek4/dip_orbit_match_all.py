import numpy as np, pandas as pd, json, sys
Z0 = 2457936.875 - 2457000
nss = pd.read_csv('teams/deepseek4/all_candidate_nss.csv', dtype={'tic': str})
info = pd.read_csv('teams/deepseek4/star_info.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info[info.group == 'EDGE'].set_index('tic')

def conj(P, e, w, T):
    o = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
        o.append(T + ((E - e * np.sin(E) + np.pi) % (2 * np.pi) - np.pi) * P / 2 / np.pi)
    return np.array(o) + Z0

for tic in sys.argv[1:]:
    r = json.load(open('teams/deepseek4/results/' + tic + '.json'))
    ds = [d for d in r.get('dips', []) if d['depth'] >= 0.05 and d['q'] < 0.3]
    ds = sorted(ds, key=lambda x: x['t'])
    print('\n==== TIC', tic, 'rank', r.get('rank'), 'dips>=5%', len(ds))
    for d in ds:
        print('  dip t %.3f dep %.3f L %.1f z %.1f p %.3f rep %.2f s%d' % (d['t'], d['depth'], d['L_h'], d['z'], d['p_emp'], d['rep'], d['sector']))
    Ppair = info.loc[tic, 'pair_lap_d'] if tic in info.index else np.nan
    for _, o in nss[nss.tic == tic].iterrows():
        if not (o.period > 4.5 * Ppair): continue
        ca = conj(o.period, o.eccentricity, np.radians(o.arg_periastron), o.t_periastron)
        print('  SOL', o.solution_type, 'P %.4f sig %.1f e %.2f' % (o.period, o.significance, o.eccentricity))
        for d in ds:
            bs = []
            for k in (0, 1):
                n = round((d['t'] - ca[k]) / o.period)
                bs.append((d['t'] - (ca[k] + n * o.period), k, n))
            b = min(bs, key=lambda z: abs(z[0]))
            print('    t %.3f dep %.3f -> kind%d off %+.2f d n %d' % (d['t'], d['depth'], b[1], b[0], b[2]))
