import numpy as np, json, time

tic = '458740670'
j = json.load(open(f'teams/deepseek3/cache/five_laps/{tic}/timing_tess.json'))
D = {}
for pair in 'AB':
    rows = j[pair]['rows']
    t = np.array([r['t_mean'] for r in rows]); y = np.array([r['shift_min'] for r in rows]) / 1440.0
    e = np.array([r['err_min'] for r in rows]) / 1440.0
    D[pair] = (t, y, e)
t0 = np.mean(np.concatenate([D[k][0] for k in 'AB']))
A = []; y = []; e = []
for i, pair in enumerate('AB'):
    t, yy, ee = D[pair]
    c = np.zeros((len(t), 6))
    c[:, i*2] = 1; c[:, i*2+1] = t - t0
    c[:, 4] = np.sin(2*np.pi*t/245.7); c[:, 5] = np.cos(2*np.pi*t/245.7)
    A.append(c); y.append(yy); e.append(ee)
y = np.concatenate(y); e = np.concatenate(e)
# design for a period is same static columns + sin/cos
A_static = np.vstack([np.column_stack([np.ones(7)*(i==0), (D[pair][0]-t0)*(i==0) if False else np.zeros(7)]) for i, pair in enumerate('AB')])
# easier build function
tt = np.concatenate([D[k][0] for k in 'AB'])

def design(P):
    X = np.zeros((14, 6)); X[:7, 0] = 1; X[7:, 2] = 1
    X[:7, 1] = tt[:7]-t0; X[7:, 3] = tt[7:]-t0
    X[:, 4] = np.sin(2*np.pi*tt/P); X[:, 5] = np.cos(2*np.pi*tt/P)
    return X

def chi_for(P, y, e):
    X = design(P); w = 1/e**2
    Xw = X*np.sqrt(w)[:, None]; yw = y*np.sqrt(w)
    co, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    return np.sum((yw - Xw@co)**2)

# period grid, log spaced, also dense around the interesting 240-250
Pgrid = np.exp(np.linspace(np.log(40), np.log(6000), 1500))
t_start = time.time()
chi = np.array([chi_for(P, y, e) for P in Pgrid])
print('real scan time', round(time.time()-t_start,1), 's; best', Pgrid[np.argmin(chi)], chi.min())
rng = np.random.default_rng(777)
minchi = []
for b in range(300):
    yb = y.copy()
    yb[:7] = rng.permutation(y[:7]); yb[7:] = rng.permutation(y[7:])
    cb = np.array([chi_for(P, yb, e) for P in Pgrid])
    minchi.append(cb.min())
minchi = np.array(minchi)
print('fake minchi percentiles', np.percentile(minchi, [0, 5, 50, 95, 100]))
print('fakes with minchi <= real:', np.sum(minchi <= chi.min()), 'of', len(minchi))
json.dump(dict(real_minchi=float(chi.min()), real_bestP=float(Pgrid[np.argmin(chi)]),
               fake_minchi=minchi.tolist()), open(f'teams/deepseek3/cache/five_laps/{tic}/fake_period_search.json', 'w'))
