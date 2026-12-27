"""Slow swing of the pair's centre (both stars' speeds) -> predicted eclipse delays, nothing free -> TESS.   confirm_g.py LEADS.csv OUT.csv nworkers   (columns source_id,ra,dec,G,P_in,P_out,f0,tref,ph1)"""
import sys, time, traceback, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/tess-drift/bulk/')
from scipy.optimize import least_squares
from multiprocessing import Pool
import gam, etv, quadcheck
from confirm import tic_of, delay, amp, BT, D, C, W
from dark import kep
from search import nullfit, coef
T = None


def orb(p, t):
    K, P, h, k, T0 = p[-5:]; e = min(h * h + k * k, .95); w = np.arctan2(k, h); nu = kep(t, P, e, T0); return K * (np.cos(nu + w) + e * np.cos(w))


def orbit(t, y, e, dv, P0, nboot=60, seed=0):
    B = np.stack([np.ones(len(t)), (dv - dv.mean()) / 100.]); _, sj = nullfit(B, y, e); k = np.ones(len(t), bool); rng = np.random.default_rng(seed)
    F = lambda p, tt, yy, ee, BB: (p[:2] @ BB + orb(p, tt) - yy) / ee
    def fit(tt, yy, ee, BB, p0):
        lo = [-np.inf, -np.inf, 0, max(15, .3 * P0), -.96, -.96, -np.inf]; hi = [np.inf, np.inf, 300, 3 * P0, .96, .96, np.inf]; p0 = np.clip(p0, np.array(lo) + 1e-6, np.array(hi) - 1e-6); return least_squares(F, p0, args=(tt, yy, ee, BB), bounds=(lo, hi), loss='soft_l1', x_scale='jac', max_nfev=300)
    best = []
    for Pq in P0 * np.array([.9, 1, 1.1]):
        for e0 in (.05, .5):
            for w0 in (0, 2.1, 4.2):
                for ph in (0, .33, .66):
                    nu = kep(t, Pq, e0, t[0] + ph * Pq); G = np.vstack([B, np.cos(nu + w0) + e0 * np.cos(w0)]); c, r = coef(G, y, e, sj * .5)
                    if c[-1] > 0: best.append((np.sum(np.minimum((r / np.hypot(e, .5 * sj)) ** 2, 25)), np.r_[c, Pq, np.sqrt(e0) * np.cos(w0), np.sqrt(e0) * np.sin(w0), t[0] + ph * Pq]))
    best.sort(key=lambda x: x[0]); sol = None
    for _, p0 in best[:6]:
        s = fit(t, y, np.hypot(e, .3 * sj), B, p0)
        if sol is None or s.cost < sol.cost: sol = s
    r = y - sol.x[:2] @ B - orb(sol.x, t); z = r / np.hypot(e, .5); g = np.abs(z - np.median(z)) < 6 * max(1.4826 * np.median(np.abs(z - np.median(z))), .5); g = g if (~g).sum() <= .12 * len(t) else k; t, y, e, B = t[g], y[g], e[g], B[:, g]; r = r[g]
    _, s1 = nullfit(np.ones((1, len(r))), r, e); ee = np.hypot(e, s1); sol = fit(t, y, ee, B, sol.x); r = y - sol.x[:2] @ B - orb(sol.x, t); S = [sol.x]
    for b in range(nboot):
        q = fit(t, y - r + r[rng.integers(0, len(r), len(r))], ee, B, sol.x)
        if q.status > 0: S.append(q.x)
    return sol.x, np.array(S), float(s1), len(t)


def one(r):
    sid = int(r['source_id']); o = dict(source_id=sid); t0 = time.time()
    try:
        tic, TM = tic_of(r['ra'], r['dec'], r['G']); o.update(tic=tic, T=TM); t, y, e, dv, info = gam.centre(sid, r['f0'], r['tref'], r['ph1'], T[sid]); x, S, s1, n = orbit(t, y, e, dv, r['P_out']); K, P, h, k, T0 = x[-5:]; ec = h * h + k * k; q = lambda z: np.round(np.percentile(z, [16, 84]), 3).tolist(); Se = S[:, -3] ** 2 + S[:, -2] ** 2
        s3 = 1.0361e-7 * r['P_in'] * info['fac'] ** -1 * (info['Kx'] + info['Ky']) ** 2; o.update(q=info['q'], Kx=info['Kx'], Ky=info['Ky'], MX_sin3=round(s3 * info['Ky'], 3), MY_sin3=round(s3 * info['Kx'], 3), K=round(K, 2), K_r=q(S[:, -5]), P_out=round(P, 2), P_r=q(S[:, -4]), e=round(ec, 3), e_r=q(Se), w=round(float(np.degrees(np.arctan2(k, h)) % 360), 1), T0=round(T0 + BT, 1), scat=round(s1, 2), nrv=n, A_pred=round(float(K * P * D * np.sqrt(1 - ec * ec) / (2 * np.pi) / C), 1), fmass=round(float(1.0361e-7 * (1 - ec * ec) ** 1.5 * K ** 3 * P), 5))
        if tic is None: return o
        z = quadcheck.get(tic, 40)
        if not z: o['note'] = 'no TESS data'; return o
        Q = etv.times(tic, r['P_in'], z)
        if Q is None: o['note'] = 'fewer than 2 sectors'; return o
        info2, R = Q; o.update(P_tess=info2['P'], d1=round(info2['d1'], 4), d2=round(info2['d2'], 4), ph2=round(info2['ph2'], 4), nsec=len(set(a[0] for a in R)), med_te=round(float(np.median([a[3] for a in R])), 1) if R else None); np.save(W + 'conf/g%d.npy' % tic, np.array([(a[0], a[1], a[2], a[3], 0 if a[4] == 'p' else 1, a[5], a[6]) for a in R])); np.save(W + 'conf/g%d_orb.npy' % tic, S)
        R = [a for a in R if a[3] < 400]; kinds = [k for k in 'ps' if sum(a[4] == k for a in R) >= 2]; R = [a for a in R if a[4] in kinds]
        if len(set(a[0] for a in R)) < 4: o['note'] = 'fewer than 4 timed sectors'; return o
        b, _, _ = amp(R, x, info2['P'], kinds); V = [amp(R, y_, info2['P'], kinds)[0] for y_ in S[1:41]]; o.update({k: round(v, 3) for k, v in b.items()}); o.update(s_spread=round(float(np.std([v['s'] for v in V])), 3)); rng = np.random.default_rng(3); N = []
        for _ in range(200):
            y_ = x.copy(); y_[-4] *= np.exp(rng.uniform(-.7, .7)); y_[-1] += rng.uniform(0, 1) * y_[-4]; N.append(amp(R, y_, info2['P'], kinds)[0]['jit1'])
        o['luck'] = round(float(np.mean(np.array(N) <= b['jit1'] + 1e-9)), 3)
    except Exception as ex: o['note'] = 'error ' + repr(ex)[:100] + traceback.format_exc()[-160:].replace('\n', ' ')
    o['sec'] = round(time.time() - t0, 1); return o


if __name__ == '__main__':
    J = pd.read_csv(sys.argv[1]).to_dict('records'); ids = {int(j['source_id']) for j in J}; T = {k: v for k, v in gam.table().items() if k in ids}; R = []; t0 = time.time(); print(len(J), 'leads', flush=True)
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as p:
        for i, r in enumerate(p.imap_unordered(one, J)):
            R.append(r); pd.DataFrame(R).to_csv(sys.argv[2], index=False)
            if i % 10 == 9: print(i + 1, 'of', len(J), '%.0f s' % (time.time() - t0), flush=True)
    print('done', len(R), '%.0f s' % (time.time() - t0))
