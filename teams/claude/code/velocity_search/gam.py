"""Third stars from the centre of the pair itself. Both stars' speeds in one visit give the speed of their centre: g = (vX + q vY)/(1+q), whatever the pair is doing.
X = the star that moves away after the main eclipse (known from the eclipse clock), so mixed-up labels don't matter. q is fitted along (extra base column vX - vY).
usage: gam.py OUT.csv [ids.npy|-] [nshuffle]"""
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/tess-drift/bulk/')
from multiprocessing import Pool
from search import W, L, nullfit, coef
D0 = None


def table():
    d = pd.read_pickle(W + 'rvd.pkl')
    v = d[(d.rv_validity_flag_primary == 1) & (d.rv_validity_flag_secondary == 1) & np.isfinite(d.radial_velocity_primary) & np.isfinite(d.radial_velocity_secondary) & np.isfinite(d.radial_velocity_primary_error) & np.isfinite(d.radial_velocity_secondary_error)]
    return {k: np.stack([g.obs_time_rv.values.astype(float), g.radial_velocity_primary.values.astype(float), g.radial_velocity_primary_error.values.astype(float), g.radial_velocity_secondary.values.astype(float), g.radial_velocity_secondary_error.values.astype(float)]) for k, g in v.groupby('source_id') if len(g) >= 8}


def centre(s, f0, tref, ph1, z):
    """returns t, centre speed, error, vX - vY, info"""
    o = np.argsort(z[0]); t, a, ea, b, eb = z[:, o]; best = None
    for fac in (1., .5, 2.):
        x = 2 * np.pi * ((t - tref) * f0 * fac); pe = 2 * np.pi * ph1 * (fac if fac != 1 else 1)
        for sh in ((0.,) if fac != .5 else (0., np.pi)):              # half frequency: either eclipse can be the main one
            sn = np.sin(x - pe + sh); up = sn > 0; hi = a > b; X = np.where(up == hi, a, b); Y = np.where(up == hi, b, a); eX = np.where(up == hi, ea, eb); eY = np.where(up == hi, eb, ea)
            # X = g + Kx sn, Y = g - Ky sn: judge the clock by the difference of the two speeds
            dv = X - Y; e = np.hypot(eX, eY); A = np.stack([sn, np.cos(x - pe + sh), np.sin(2 * x), np.cos(2 * x)][:4 if len(t) >= 14 else 2]); w = 1 / np.hypot(e, 5.); c, *_ = np.linalg.lstsq((A * w).T, dv * w, rcond=None); r = (dv - c @ A) * w; ch = float(np.median(np.abs(r))) * (1 if fac == 1 else 1.15)
            if best is None or ch < best[0]: best = (ch, fac, sh, X, Y, eX, eY, sn, c)
    ch, fac, sh, X, Y, eX, eY, sn, c = best
    # Wilson line X = (1+q) g - q Y, errors in both, robust
    q = 1.
    for _ in range(25):
        w = 1 / np.sqrt(eX ** 2 + (q * eY) ** 2 + 4.); r0 = X - np.median(X + q * Y) + q * Y; k = np.abs(r0) < 5 * max(1.4826 * np.median(np.abs(r0)), 3); mX, mY = np.average(X[k], weights=w[k] ** 2), np.average(Y[k], weights=w[k] ** 2)
        sxx, syy, sxy = (np.sum((w[k] * u) * (w[k] * v)) for u, v in ((X[k] - mX, X[k] - mX), (Y[k] - mY, Y[k] - mY), (X[k] - mX, Y[k] - mY))); lam = np.median(eX[k] ** 2) / max(np.median(eY[k] ** 2), 1e-6)
        sl = (sxx - lam * syy + np.sqrt((sxx - lam * syy) ** 2 + 4 * lam * sxy ** 2)) / (2 * sxy) if sxy != 0 else -1; q2 = float(np.clip(-sl, .1, 10)); done = abs(q2 - q) < 1e-5; q = q2
        if done: break
    y = (X + q * Y) / (1 + q); e = np.sqrt(eX ** 2 + (q * eY) ** 2) / (1 + q); g0 = np.median(y); Kd = np.percentile(np.abs(X - Y), 90)
    return t, y, np.maximum(e, .1), X - Y, dict(fac=fac, q=round(q, 3), dv90=round(float(Kd), 1), clock=round(ch, 2), Kx=round(float(Kd * q / (1 + q)), 1), Ky=round(float(Kd / (1 + q)), 1), gam=round(float(g0), 1))


def star(a):
    s, f0, tref, ph1, ns, z = a; t, y, e, dv, info = centre(s, f0, tref, ph1, z); n = len(t); o = dict(source_id=s, n=n, span=round(np.ptp(t)), P_pair=1 / f0, **info)
    B = np.stack([np.ones(n), (dv - dv.mean()) / 100.]); k = np.ones(n, bool)
    for _ in range(3):
        _, sj = nullfit(B[:, k], y[k], e[k]); c, _ = coef(B[:, k], y[k], e[k], sj); r = (y - c @ B) / np.hypot(e, sj); m = np.abs(r - np.median(r[k])) < 6 * max(1.4826 * np.median(np.abs(r[k] - np.median(r[k]))), .5)
        if (~m).sum() > .12 * n or (m == k).all(): break
        k = m
    t, y, e, B = t[k], y[k], e[k], B[:, k]; n = len(t); LL, sj = nullfit(B, y, e); o.update(used=n, med_err=round(float(np.median(e)), 2), jit=round(float(sj), 2))
    pmin = max(10 / (f0 * info['fac']), 20.)
    if n < 9 or np.ptp(t) < 500 or pmin > 800: return o
    pg = np.zeros(1); out = np.zeros(12); L.outer(n, np.ascontiguousarray(t), np.ascontiguousarray(y), np.ascontiguousarray(e), len(B), np.ascontiguousarray(B), pmin, 4000., .2, ns, 4, int(s) & 0xFFFFFFFF, out, pg, 0)
    o.update(S=round(out[0], 4), P_out=round(out[1], 2), ec=int(out[2]), p=round(out[4], 5), nsh=int(out[5]), rms0=round(out[7], 2), rms1=round(out[8], 2), K_out=round(out[9], 2)); return o


if __name__ == '__main__':
    T = table(); e = pd.read_csv(W + 'eb_g15.csv').drop_duplicates('source_id').set_index('source_id'); e['ph1'] = e.derived_primary_ecl_phase.fillna(0); ids = np.load(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != '-' else list(T); ns = int(sys.argv[3]) if len(sys.argv) > 3 else 60; t0 = time.time()
    J = [(int(s), float(e.frequency[s]), float(e.reference_time[s]), float(e.ph1[s]), ns, T[s]) for s in ids if s in T and s in e.index]; print(len(T), 'pairs with 8 or more double visits;', len(J), 'in the list', flush=True)
    with Pool(2) as p: R = [r for r in p.imap_unordered(star, J, chunksize=8)]
    d = pd.DataFrame(R); d['G'] = d.source_id.map(e.g_median); d.to_csv(sys.argv[1], index=False); print(len(d), 'done', d.S.notna().sum() if 'S' in d else 0, 'searched', '%.0f s' % (time.time() - t0))
