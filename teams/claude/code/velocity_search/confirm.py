"""Take a velocity lead, fit the full orbit, predict the eclipse delays, measure them with TESS, compare.
usage: confirm.py LEADS.csv OUT.csv [nworkers]   LEADS.csv: source_id,ra,dec,P_in,P_out (velocity lap), kind (pair|third)"""
import sys, os, json, time, traceback, numpy as np, pandas as pd, requests
from scipy.optimize import least_squares
from multiprocessing import Pool
os.environ['OMP_NUM_THREADS'] = '1'
W = '/home/claude/tess-drift/bulk/'; sys.path.insert(0, W)
from search import load, base, nullfit, coef, clean
from dark import kep
import etv, quadcheck
C = 299792.458; D = 86400.; BT = 2455197.5 - 2457000.      # velocity clock (days since J2010) to BTJD


def tic_of(ra, dec, G):
    q = {'service': 'Mast.Catalogs.Tic.Cone', 'params': {'ra': ra, 'dec': dec, 'radius': 0.0035}, 'format': 'json', 'pagesize': 30, 'page': 1}
    for k in range(5):
        try:
            d = requests.post('https://mast.stsci.edu/api/v0/invoke', data={'request': json.dumps(q)}, timeout=60).json()['data']; break
        except Exception: time.sleep(3 * (k + 1)); d = []
    d = [(abs((x.get('GAIAmag') or 99) - G) + .3 * x['dstArcSec'], int(x['ID']), x['Tmag']) for x in d if x.get('Tmag')]
    return min(d)[1:] if d else (None, None)


def model(p, t, tr, fin, H):
    """p: g, 2H inner, K, P, h=sqrt(e)cos w, k=sqrt(e)sin w, T0"""
    K, P, h, k, T0 = p[-5:]; e = min(h * h + k * k, .95); w = np.arctan2(k, h); nu = kep(t, P, e, T0)
    return p[:1 + 2 * H] @ base(t - tr, fin, H) + K * (np.cos(nu + w) + e * np.cos(w))


def orbit(sid, f, P0, tref, seed=0, nboot=60):
    d = load(sid); t, v, er = d[:3]; H = 2 if len(t) >= 20 else 1; B = base(t - tref, f, H); g = clean(B, v, er); t, v, er, B = t[g], v[g], er[g], B[:, g]; best = None; rng = np.random.default_rng(seed)
    _, sj = nullfit(B, v, er)
    def fit(tt, vv, ee, p0):
        F = lambda p: (model(p, tt, tref, f, H) - vv) / ee
        lo = [-np.inf] * (1 + 2 * H) + [0, max(15, .3 * P0), -.96, -.96, -np.inf]; hi = [np.inf] * (1 + 2 * H) + [400, 3 * P0, .96, .96, np.inf]
        return least_squares(F, p0, bounds=(lo, hi), loss='soft_l1', x_scale='jac', max_nfev=300)
    for Pq in P0 * np.array([.9, 1, 1.1]):
        for e0 in (.1, .5):
            for w0 in (0, 2.1, 4.2):
                for ph in (0, .33, .66):
                    nu = kep(t, Pq, e0, t[0] + ph * Pq); G = np.vstack([B, np.cos(nu + w0) + e0 * np.cos(w0)]); c, r = coef(G, v, er, sj * .5)
                    if c[-1] <= 0: continue
                    x2 = np.sum((r / np.hypot(er, .5 * sj)) ** 2)
                    if best is None: best = []
                    best.append((x2, np.r_[c, Pq, np.sqrt(e0) * np.cos(w0), np.sqrt(e0) * np.sin(w0), t[0] + ph * Pq]))
    best.sort(key=lambda x: x[0]); sol = None
    for x2, p0 in best[:6]:
        s = fit(t, v, np.hypot(er, .3 * sj), p0)
        if sol is None or s.cost < sol.cost: sol = s
    r = v - model(sol.x, t, tref, f, H); _, s1 = nullfit(np.ones((1, len(r))), r, er); ee = np.hypot(er, s1); sol = fit(t, v, ee, sol.x); r = v - model(sol.x, t, tref, f, H); S = [sol.x]
    for b in range(nboot):                                    # resampled leftovers: honest spread of the orbit
        vb = v - r + r[rng.integers(0, len(r), len(r))]; q = fit(t, vb, ee, sol.x)
        if q.status > 0: S.append(q.x)
    return sol.x, np.array(S), H, float(s1), len(t)


def delay(p, tb):
    """light travel delay in seconds predicted by the velocity orbit, tb in BTJD; positive = eclipses late if the velocities belong to the pair"""
    K, P, h, k, T0 = p[-5:]; e = min(h * h + k * k, .95); w = np.arctan2(k, h); nu = kep(np.asarray(tb) - BT, P, e, T0); A = K * P * D * np.sqrt(1 - e * e) / (2 * np.pi) / C
    return A * np.sqrt(1 - e * e) / (1 + e * np.cos(nu)) * np.sin(nu + w)


def amp(R, p, P, kinds):
    """fit eclipse times: per kind a start and a slope (shared period), plus s x predicted delay"""
    t = np.array([r[1] for r in R]); y = np.array([r[2] for r in R]); er = np.hypot([r[3] for r in R], 4.); k = np.array([r[4] for r in R]); g = delay(p, t)
    A = np.stack([(k == x).astype(float) for x in kinds] + [(t - t.mean()) / 1000.]); w = 1 / er; B = np.vstack([A, g])
    def go(M, ex):
        ww = 1 / np.hypot(er, ex); c, *_ = np.linalg.lstsq((M * ww).T, y * ww, rcond=None); r = y - c @ M; return c, float(np.sum((r * ww) ** 2)), np.sqrt(np.diag(np.linalg.pinv((M * ww) @ (M * ww).T)))
    def jit(M):                                                 # extra scatter that makes chi2 = degrees of freedom
        nd = len(y) - len(M)
        if nd < 1: return 0.
        if go(M, 0.)[1] <= nd: return 0.
        a, b = 0., 5000.
        for _ in range(40):
            m = (a + b) / 2; a, b = (m, b) if go(M, m)[1] > nd else (a, m)
        return b
    j1 = jit(B); c1, x1, e1 = go(B, j1); c0, x0, _ = go(A, j1); j0 = jit(A)
    return dict(s=float(c1[-1]), s_err=float(e1[-1]), dchi=x0 - x1, jit1=j1, jit0=j0, nt=len(y), dof=len(y) - len(B)), y - c0 @ A, (y - c1[:-1] @ A, g, t, er, k)


def one(r):
    o = dict(source_id=int(r['source_id'])); t0 = time.time()
    try:
        tic, T = tic_of(r['ra'], r['dec'], r['G']); o.update(tic=tic, T=T)
        f = 1 / r['P_in']; x, S, H, s1, n = orbit(int(r['source_id']), f, r['P_out'], r['tref']); K, P, h, k, T0 = x[-5:]; e = h * h + k * k
        q = lambda z: np.round(np.percentile(z, [16, 84]), 3).tolist(); Se = S[:, -3] ** 2 + S[:, -2] ** 2; Am = S[:, -5] * S[:, -4] * D * np.sqrt(1 - np.minimum(Se, .9)) / (2 * np.pi) / C
        o.update(K=round(K, 2), K_r=q(S[:, -5]), P_out=round(P, 2), P_r=q(S[:, -4]), e=round(e, 3), e_r=q(Se), w=round(float(np.degrees(np.arctan2(k, h)) % 360), 1), T0=round(T0 + BT, 1), scat=round(s1, 2), nrv=n, A_pred=round(float(K * P * D * np.sqrt(1 - e * e) / (2 * np.pi) / C), 1), A_r=q(Am), K_in=round(float(np.hypot(x[1], x[2])), 2), fmass=round(float(1.0361e-7 * (1 - e * e) ** 1.5 * K ** 3 * P), 4))
        if tic is None: return o
        z = quadcheck.get(tic, 40)
        if not z: o['note'] = 'no TESS data'; return o
        Q = etv.times(tic, r['P_in'], z)
        if Q is None: o['note'] = 'fewer than 2 sectors'; return o
        info, R = Q; o.update(P_tess=info['P'], d1=round(info['d1'], 4), d2=round(info['d2'], 4), ph2=round(info['ph2'], 4), nsec=len(set(a[0] for a in R)), med_te=round(float(np.median([a[3] for a in R])), 1) if R else None)
        np.save(W + 'conf/%d.npy' % tic, np.array([(a[0], a[1], a[2], a[3], 0 if a[4] == 'p' else 1, a[5], a[6]) for a in R])); np.save(W + 'conf/%d_orb.npy' % tic, S)
        R = [a for a in R if a[3] < 400]; kinds = [k for k in 'ps' if sum(a[4] == k for a in R) >= 2]; R = [a for a in R if a[4] in kinds]
        if len(set(a[0] for a in R)) < 4: o['note'] = 'fewer than 4 timed sectors'; return o
        b, _, _ = amp(R, x, info['P'], kinds); V = [amp(R, y, info['P'], kinds)[0] for y in S[1:41]]
        o.update({k: round(v, 3) for k, v in b.items()}); o.update(s_spread=round(float(np.std([v['s'] for v in V])), 3), dchi_med=round(float(np.median([v['dchi'] for v in V])), 1)); rng = np.random.default_rng(3); N = []
        for _ in range(200):                                    # invented orbits, same shape and size, any date and any lap from 0.5 to 2 times
            y = x.copy(); y[-4] *= np.exp(rng.uniform(-.7, .7)); y[-1] += rng.uniform(0, 1) * y[-4]; a = amp(R, y, info['P'], kinds)[0]; N.append((a['dchi'] / max(1, 1), a['s'], a['jit1']))
        N = np.array(N); o['luck'] = round(float(np.mean(N[:, 2] <= b['jit1'] + 1e-9)), 3)
    except Exception as ex:
        o['note'] = 'error ' + repr(ex)[:120] + traceback.format_exc()[-160:].replace('\n', ' ')
    o['sec'] = round(time.time() - t0, 1); return o


if __name__ == '__main__':
    os.makedirs(W + 'conf', exist_ok=True); x = pd.read_csv(sys.argv[1]); J = x.to_dict('records'); R = []; t0 = time.time()
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as p:
        for i, r in enumerate(p.imap_unordered(one, J)):
            R.append(r); pd.DataFrame(R).to_csv(sys.argv[2], index=False)
            if i % 10 == 9: print(i + 1, 'of', len(J), '%.0f s' % (time.time() - t0), flush=True)
    print('done', len(R), '%.0f s' % (time.time() - t0))
