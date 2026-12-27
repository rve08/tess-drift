"""48-ds2-0: own per-sector eclipse model for TESS light curves (exploration + final).

Model (per sector, each of primary and secondary):
  G(x; h, p) = exp(-ln2 * (|x|/h)^p)    (h = HWHM, FWHM = 2h, p = shape)
  x = wrapped(t - T_c; local period P), averaged over the exposure time
  y = b0 + b1*(t-tref) + b2*(t-tref)^2 - d_p G_p - d_s G_s
Free: b0,b1,b2, d_p,h_p,d_s,h_s, local P, T_p,T_s; shape exponents can be fixed or free.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import least_squares

LN2 = np.log(2.0)
_GLX, _GLW = np.polynomial.legendre.leggauss(5)


def profile(x, h, p):
    z = np.abs(x) / h
    return np.exp(-LN2 * np.minimum(z ** p, 700.0))


def gbar_periodic(t, T, P, texp, h, p):
    # exposure-averaged periodic profile
    x = ((t - T + 0.5 * P) % P) - 0.5 * P
    xx = x[:, None] + _GLX[None, :] * (0.5 * texp)
    return (profile(xx, h, p) @ _GLW) * 0.5


def model(theta, t, texp, tref, pp, ps):
    b0, b1, b2, dp, hp, ds, hs, P, Tp, Ts = theta[:10]
    if pp is None:
        pp = theta[10]
    if ps is None:
        ps = theta[11] if len(theta) > 11 else pp
    dt = t - tref
    y = b0 + b1 * dt + b2 * dt * dt
    y = y - dp * gbar_periodic(t, Tp, P, texp, hp, pp)
    y = y - ds * gbar_periodic(t, Ts, P, texp, hs, ps)
    return y


def initial_centres(t, y, P0):
    """Find primary and secondary dip phases by phase-binned means at nominal P0."""
    t0 = t.min()
    ph = ((t - t0) / P0) % 1.0
    nb = 400
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    cnt = np.bincount(bi, minlength=nb)
    mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
    valid = cnt > 0
    kp = int(np.argmin(np.where(valid, mean, 9.0)))
    cp = (kp + 0.5) / nb
    pc = (np.arange(nb) + 0.5) / nb
    sep = ((pc - cp + 0.5) % 1.0) - 0.5
    mask_s = (np.abs(sep) > 0.25) & (np.abs(sep) < 0.5)
    ks = int(np.argmin(np.where(valid & mask_s, mean, 9.0)))
    cs = (ks + 0.5) / nb
    return t0 + cp * P0, t0 + cs * P0, 1 - mean[kp], 1 - mean[ks]


def fit_sector(rec, P0, p_init=(3.0, 1.6), fix_p=False, clip=5.0, verbose=False, h_init=None, fix_P=False):
    """Fit one sector.  rec needs t, y, texp (days)."""
    t = np.asarray(rec["t"], float)
    y = np.asarray(rec["y"], float)
    texp = float(rec.get("texp", np.median(np.diff(t))))
    tref = float(np.mean(t))
    Tp0, Ts0, dp0, ds0 = initial_centres(t, y, P0)
    h0p = P0 * 0.0165  # ~3.6 h for 9.04 d, 1.37 h for 3.48 d
    h0s = h0p * (0.75 if P0 < 5 else 1.0)
    if h_init is not None:
        h0p, h0s = h_init
    # sensible starting depths
    dp0 = max(dp0, 0.01) * 1.1
    ds0 = max(ds0, 0.005) * 1.1
    if fix_p:
        theta0 = np.array([1.0, 0.0, 0.0, dp0, h0p, ds0, h0s, P0, Tp0, Ts0])
        pp, ps = p_init
    else:
        theta0 = np.array([1.0, 0.0, 0.0, dp0, h0p, ds0, h0s, P0, Tp0, Ts0, p_init[0], p_init[1]])
        pp = ps = None
    lo = np.array([0.9, -0.05, -0.005, 0.003, 0.02, 0.001, 0.02, P0 * 0.995, Tp0 - P0 / 2, Ts0 - P0 / 2])
    hi = np.array([1.1, 0.05, 0.005, 0.6, min(0.6, P0 * 0.08), 0.6, min(0.6, P0 * 0.08), P0 * 1.005, Tp0 + P0 / 2, Ts0 + P0 / 2])
    if fix_P:
        lo[7] = P0 * (1 - 1e-9)
        hi[7] = P0 * (1 + 1e-9)
    if not fix_p:
        lo = np.concatenate([lo, [1.0, 1.0]])
        hi = np.concatenate([hi, [8.0, 8.0]])
    mask = np.isfinite(t) & np.isfinite(y)
    t, y = t[mask], y[mask]
    res = None
    for it in range(3):
        def fun(th):
            return model(th, t, texp, tref, pp, ps) - y
        res = least_squares(fun, theta0, bounds=(lo, hi), x_scale="jac", max_nfev=4000)
        r = res.fun
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
        good = np.abs(r - np.median(r)) < clip * max(sig, 1e-5)
        if it < 2:
            t, y = t[good], y[good]
            # adjust centre bounds relative to current solution
            theta0 = res.x.copy()
            Tp_c, Ts_c, P_c = res.x[8], res.x[9], res.x[7]
            theta0[8] = Tp_c + ((theta0[8] - Tp_c + P_c / 2) % P_c) - P_c / 2
            theta0[9] = Ts_c + ((theta0[9] - Ts_c + P_c / 2) % P_c) - P_c / 2
            if fix_P:
                lo[7:10] = [P0 * (1 - 1e-9), theta0[8] - P_c / 2, theta0[9] - P_c / 2]
                hi[7:10] = [P0 * (1 + 1e-9), theta0[8] + P_c / 2, theta0[9] + P_c / 2]
            else:
                lo[7:10] = [P_c * 0.995, theta0[8] - P_c / 2, theta0[9] - P_c / 2]
                hi[7:10] = [P_c * 1.005, theta0[8] + P_c / 2, theta0[9] + P_c / 2]
    th = res.x
    r = res.fun
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    # covariance from jacobian * residual variance, scaled by sqrt(chi2red) for red noise
    n, k = len(t), len(th)
    J = res.jac
    try:
        cov = np.linalg.pinv(J.T @ J) * (sig ** 2)
        err = np.sqrt(np.maximum(np.diag(cov), 0))
    except Exception:
        err = np.full(k, np.nan)
    out = dict(n=len(t), n_removed=int(mask.sum() - n), resid_sigma=float(sig), success=bool(res.success),
               b0=th[0], b1=th[1], b2=th[2], d_p=th[3], h_p=th[4], d_s=th[5], h_s=th[6], P_local=th[7],
               T_p=th[8], T_s=th[9], e_d_p=err[3], e_h_p=err[4], e_d_s=err[5], e_h_s=err[6], e_P=err[7],
               e_T_p=err[8], e_T_s=err[9], fwhm_p_h=2 * th[4] * 24, fwhm_s_h=2 * th[6] * 24,
               e_fwhm_p_h=2 * err[4] * 24, e_fwhm_s_h=2 * err[6] * 24,
               texp_s=texp * 86400, tmean=tref, t_first=float(t.min()), t_last=float(t.max()))
    if not fix_p:
        out["p_p"] = th[10]
        out["p_s"] = th[11]
    else:
        out["p_p"], out["p_s"] = pp, ps
    if verbose:
        print(out)
    return out, res
