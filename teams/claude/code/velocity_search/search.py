"""Outer orbits of eclipsing pairs from Gaia's per-visit velocities, with the pair's own period known from its eclipses.
usage: search.py OUT.csv [ids.npy] [nshuffle]"""
import sys, os, ctypes, time, numpy as np, pandas as pd
from multiprocessing import Pool
W = '/home/claude/tess-drift/bulk/'
L = ctypes.CDLL(W + 'outer.so'); dp = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
L.outer.argtypes = [ctypes.c_int, dp, dp, dp, ctypes.c_int, dp, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_int, ctypes.c_int, ctypes.c_ulonglong, dp, dp, ctypes.c_int]
L.null_fit.argtypes = [ctypes.c_int, ctypes.c_int, dp, dp, dp, dp]; L.null_fit.restype = ctypes.c_double
Z = {c: np.load(W + 'pack/%s.npy' % c, mmap_mode='r') for c in ('obs_time_rv', 'radial_velocity', 'radial_velocity_error', 'rv_validity_flag', 'rv_assumed_sb2', 'vbroad')}
IDS, ST, CT = (np.load(W + 'pack/%s.npy' % c) for c in ('ids', 'start', 'count'))


def load(s, valid=True):
    k = np.searchsorted(IDS, s)
    if k >= len(IDS) or IDS[k] != s: return None
    q = slice(ST[k], ST[k] + CT[k]); t, v, e, f = (np.array(Z[c][q], float) for c in ('obs_time_rv', 'radial_velocity', 'radial_velocity_error', 'rv_validity_flag'))
    m = np.isfinite(t) & np.isfinite(v) & np.isfinite(e) & (e > 0)
    if valid: m &= f == 1
    return t[m], v[m], np.maximum(e[m], 0.1), int(CT[k]), float(np.nanmean(np.array(Z['rv_assumed_sb2'][q], float)))


def base(t, f, H):
    x = 2 * np.pi * t * f; return np.stack([np.ones_like(t)] + [g(h * x) for h in range(1, H + 1) for g in (np.sin, np.cos)])


def nullfit(D, v, e):
    s = np.zeros(1); D = np.ascontiguousarray(D); return L.null_fit(len(v), len(D), D, np.ascontiguousarray(v), np.ascontiguousarray(e), s), s[0]


def coef(D, v, e, s):
    w = 1 / np.hypot(e, s); c, *_ = np.linalg.lstsq((D * w).T, v * w, rcond=None); return c, v - c @ D


def clean(D, v, e, nmax=0.12):
    """drop at most a few wild velocities (5 robust sigma from the pair's own curve)"""
    k = np.ones(len(v), bool)
    for _ in range(3):
        _, s = nullfit(D[:, k], v[k], e[k]); c, _ = coef(D[:, k], v[k], e[k], s); r = v - c @ D; z = r / np.hypot(e, s)
        mad = 1.4826 * np.median(np.abs(z[k] - np.median(z[k]))); n = np.abs(z - np.median(z[k])) < 5 * max(mad, 0.3)
        if (~n).sum() > nmax * len(v) or (n == k).all(): break
        k = n
    return k


def star(a):
    s, f0, tref, ph1, ns = a
    d = load(s)
    if d is None: return None
    t, v, e, nall, sb2 = d; n = len(t); o = dict(source_id=s, n=n, nall=nall, sb2=round(sb2, 2))
    if n < 14: return o
    span = np.ptp(t); o.update(span=round(span), med_err=round(float(np.median(e)), 2))
    if span < 700: return o
    if n > 390: q = np.sort(np.random.default_rng(1).permutation(n)[:390]); t, v, e = t[q], v[q], e[q]; n = 390
    H = 2 if n >= 20 else 1; tt = t - tref; best = None
    L0, s0 = nullfit(np.ones((1, n)), v, e)
    for fac in (1., .5, 2.):
        for df in np.linspace(-1, 1, 9) * .06 / span if fac == 1 else (0.,):
            f = f0 * fac + df; D = base(tt, f, H); LL, _ = nullfit(D, v, e)
            LL += 0 if fac == 1 else 12          # other multiples must be clearly better
            if best is None or LL < best[0]: best = (LL, f, fac)
    f = best[1]; D = base(tt, f, H); k = clean(D, v, e); t, v, e, tt = t[k], v[k], e[k], tt[k]; n = len(t); D = base(tt, f, H)
    LL, sj = nullfit(D, v, e); c, r = coef(D, v, e, sj); L0, s0 = nullfit(np.ones((1, n)), v, e)
    # phase of the pair's velocity curve against the main eclipse: x = K sin(2 pi (phase - eclipse))
    a1, b1 = c[1], c[2]; pe = 2 * np.pi * ph1 * (best[2] if best[2] != 1 else 1); Ks, Kc = a1 * np.cos(pe) + b1 * np.sin(pe), -a1 * np.sin(pe) + b1 * np.cos(pe)
    o.update(used=n, P_in=1 / f, fac=best[2], dL_in=round(L0 - LL, 1), K_in=round(float(np.hypot(a1, b1)), 2), K_sin=round(float(Ks), 2), K_cos=round(float(Kc), 2), gam=round(float(c[0]), 2), jit0=round(float(s0), 2), jit=round(float(sj), 2))
    if n < 14: return o
    pmin = max(10 / f, 20.); pg = np.zeros(1); out = np.zeros(12)
    if pmin > 600: return o
    L.outer(n, np.ascontiguousarray(t), np.ascontiguousarray(v), np.ascontiguousarray(e), len(D), np.ascontiguousarray(D), pmin, 4000., .2, ns, 4, int(s) & 0xFFFFFFFF, out, pg, 0)
    o.update(S=round(out[0], 4), P_out=round(out[1], 2), ec=int(out[2]), ph=round(out[3], 1), p=round(out[4], 5), nsh=int(out[5]), rms0=round(out[7], 2), rms1=round(out[8], 2), K_out=round(out[9], 2))
    return o


def table():
    e = pd.read_csv(W + 'eb_g15.csv'); e['ph1'] = e.derived_primary_ecl_phase.fillna(0); return e.set_index('source_id')


if __name__ == '__main__':
    e = table(); ids = np.load(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != '-' else np.intersect1d(e.index.values, IDS); ns = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    J = [(int(s), float(e.frequency[s]), float(e.reference_time[s]), float(e.ph1[s]), ns) for s in ids if s in e.index]; t0 = time.time(); R = []
    with Pool(2) as p:
        for i, r in enumerate(p.imap_unordered(star, J, chunksize=16)):
            if r: R.append(r)
            if i % 5000 == 4999: print(i + 1, 'of', len(J), '%.0f s' % (time.time() - t0), flush=True); pd.DataFrame(R).to_csv(sys.argv[1], index=False)
    d = pd.DataFrame(R); d.to_csv(sys.argv[1], index=False); print(len(d), 'stars', d.S.notna().sum() if 'S' in d else 0, 'searched', '%.0f s' % (time.time() - t0))
