import numpy as np, json
from scipy.optimize import minimize_scalar

tic = '458740670'
j = json.load(open(f'teams/deepseek3/cache/five_laps/{tic}/timing_tess.json'))
data = {}
for pair in 'AB':
    rows = j[pair]['rows']
    t = np.array([r['t_mean'] for r in rows]); y = np.array([r['shift_min'] for r in rows]) / 1440.0
    e = np.array([r['err_min'] for r in rows]) / 1440.0
    # drop sector 10? keep all; its error is big
    data[pair] = (t, y, e)

def fit_at(P):
    chi2 = 0; params = {}
    for pair, (t, y, e) in data.items():
        A = np.column_stack([np.ones_like(t), t - t.mean(),
                             np.sin(2*np.pi*t/P), np.cos(2*np.pi*t/P)])
        w = 1/e**2
        Aw = A * np.sqrt(w)[:, None]; yw = y * np.sqrt(w)
        coef, *_ = np.linalg.lstsq(Aw, yw, rcond=None)
        res = y - A @ coef
        chi2 += np.sum((res/e)**2)
        params[pair] = coef
    return chi2, params

Ps = np.exp(np.linspace(np.log(40), np.log(6000), 4000))
chi = np.array([fit_at(P)[0] for P in Ps])
i = np.argmin(chi)
print('best P', Ps[i], 'chi2', chi[i])
# local refine
for _ in range(3):
    lo = Ps[i] / 1.01; hi = Ps[i] * 1.01
    r = minimize_scalar(lambda P: fit_at(P)[0], bounds=(lo, hi), method='bounded')
    print('refine', r.x, r.fun)
    i = np.argmin(np.abs(Ps - r.x))
# find local minima
loc = [(Ps[k], chi[k]) for k in range(1, len(Ps)-1) if chi[k] < chi[k-1] and chi[k] < chi[k+1]]
loc.sort(key=lambda x: x[1])
print('top local minima:')
for P, c in loc[:15]:
    print(f'  P={P:8.1f} d  chi2={c:8.1f}')
# compare with a constant + linear only model
chi0 = 0
for pair, (t, y, e) in data.items():
    A = np.column_stack([np.ones_like(t), t - t.mean()])
    w = 1/e**2
    coef, *_ = np.linalg.lstsq(A*np.sqrt(w)[:,None], y*np.sqrt(w), rcond=None)
    chi0 += np.sum(((y - A @ coef)/e)**2)
print('chi2 linear only', chi0, 'n', sum(len(v[0]) for v in data.values()))
