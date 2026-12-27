import numpy as np, json
from scipy.optimize import minimize_scalar

tic = '458740670'
j = json.load(open(f'teams/deepseek3/cache/five_laps/{tic}/timing_tess.json'))
D = {}
for pair in 'AB':
    rows = j[pair]['rows']
    t = np.array([r['t_mean'] for r in rows]); y = np.array([r['shift_min'] for r in rows]) / 1440.0
    e = np.array([r['err_min'] for r in rows]) / 1440.0
    D[pair] = (t, y, e)

def fit_shared(P, common=True):
    # common sinusoid amplitude across pairs (same c,d), separate intercept/slope per pair
    cols = []; ys = []; es = []
    t0 = np.mean(np.concatenate([D[k][0] for k in 'AB']))
    for i, pair in enumerate('AB'):
        t, y, e = D[pair]
        c = np.zeros((len(t), 4 + (2 if common else 4)))
        c[:, 0] = 1 if i == 0 else 0
        c[:, 1] = (t - t0) if i == 0 else 0
        c[:, 2] = 1 if i == 1 else 0
        c[:, 3] = (t - t0) if i == 1 else 0
        if common:
            c[:, 4] = np.sin(2 * np.pi * t / P); c[:, 5] = np.cos(2 * np.pi * t / P)
        else:
            c[:, 4 + 2 * i] = np.sin(2 * np.pi * t / P); c[:, 5 + 2 * i] = np.cos(2 * np.pi * t / P)
        cols.append(c); ys.append(y); es.append(e)
    A = np.vstack(cols); y = np.concatenate(ys); e = np.concatenate(es)
    w = 1 / e**2
    coef, *_ = np.linalg.lstsq(A * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)
    chi2 = np.sum(((y - A @ coef) / e) ** 2)
    return chi2, coef, A, y, e

Ps = np.exp(np.linspace(np.log(40), np.log(6000), 3000))
for common in [True, False]:
    ch = np.array([fit_shared(P, common)[0] for P in Ps])
    i = np.argmin(ch)
    print('common', common, 'best P', Ps[i], 'chi2', ch[i])
    loc = [(Ps[k], ch[k]) for k in range(1, len(Ps)-1) if ch[k] < ch[k-1] and ch[k] < ch[k+1]]
    loc.sort(key=lambda x: x[1])
    print(' top:', [(round(a, 1), round(b, 2)) for a, b in loc[:10]])

# chi2 at 246
for P in [91.7, 245.7, 243.3, 488, 1149, 2240, 2500]:
    print('P', P, 'common chi2', fit_shared(P, True)[0], 'separate', fit_shared(P, False)[0])
