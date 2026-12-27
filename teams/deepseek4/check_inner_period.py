import numpy as np, sys, os
sys.path.insert(0, os.path.abspath('teams/deepseek4'))
import search_lib

tic = sys.argv[1]
S = search_lib.load_star(tic)
T = np.concatenate([x['t'] for x in S]); Y = np.concatenate([x['flux'] for x in S])
# remove slow per sector with 6 d running median and normalise
Ys = []
for x in S:
    Ys.append(x['flux'] / (1 + search_lib.slow(x['t'], x['flux'] - 1, np.ones(len(x['t']), bool), 6.)))
Y = np.concatenate(Ys)
print('tic', tic, 'n', len(T), 'med', np.median(Y), 'span', T.min(), T.max())
for P in [float(x) for x in sys.argv[2:]]:
    best = None
    for p in P * (1 + np.linspace(-0.005, 0.005, 41)):
        m = search_lib.templ((T / p) % 1, Y, np.ones(len(T), bool), 200)
        if m is None: continue
        r = np.abs(Y / m - 1)
        s = np.mean(np.minimum(r, 0.3))
        if best is None or s < best[0]:
            best = (s, p)
    print('P %.4f -> best %.5f score %.5f' % (P, best[1], best[0]))
# report a simple binned dip-depth at 4.1077 and 20.82
