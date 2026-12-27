"""57-ds3-a: shared eclipse-profile model (rule_odd_eclipses.md) and loaders."""
from __future__ import annotations

import pathlib

import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
P_FID = 3.1632004
T0_FID = 1494.18614
LN2 = np.log(2.0)
_GLX, _GLW = np.polynomial.legendre.leggauss(5)
QLP_MASK = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096


def profile_avg(t, T, P, texp, h, n):
    """Exposure-averaged exp(-ln2 (|x|/h)^n), x wrapped by period P. h = HWHM."""
    x = ((t - T + 0.5 * P) % P) - 0.5 * P
    xx = x[:, None] + _GLX[None, :] * (0.5 * texp)
    z = np.abs(xx) / h
    g = np.exp(-LN2 * np.minimum(z ** n, 700.0))
    return (g @ _GLW) * 0.5


def model(theta, t, texp, tref):
    b0, b1, dp, hp, ds, hs, Tp, Ts, pp, ps = theta
    y = b0 + b1 * (t - tref)
    y = y - dp * profile_avg(t, Tp, P_FID, texp, hp, pp)
    y = y - ds * profile_avg(t, Ts, P_FID, texp, hs, ps)
    return y


def initial_centres(t, y, P0):
    t0 = float(t.min())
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
    mask_s = (np.abs(sep) > 0.2) & (np.abs(sep) < 0.5)
    ks = int(np.argmin(np.where(valid & mask_s, mean, 9.0)))
    cs = (ks + 0.5) / nb
    tm = float(np.mean(t))
    Tp = t0 + cp * P0
    Ts = t0 + cs * P0
    Tp += np.round((tm - Tp) / P0) * P0
    Ts += np.round((tm - Ts) / P0) * P0
    return Tp, Ts, max(1 - mean[kp], 0.02), max(1 - mean[ks], 0.005)


def fit_sector(t, y, texp, P0=P_FID, clip=5.0, p_init=(2.5, 2.5)):
    """Fit one sector with fixed global P0. t,y arrays; returns (out, res)."""
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    med = np.median(y)
    y = y / med
    scale = med
    texp = float(texp)
    tref = float(np.mean(t))
    Tp0, Ts0, dp0, ds0 = initial_centres(t, y, P0)
    theta0 = np.array([1.0, 0.0, min(dp0 * 1.05, 0.65), 0.035, min(ds0 * 1.05, 0.55), 0.035,
                       Tp0, Ts0, np.clip(p_init[0], 1.2, 4.0), np.clip(p_init[1], 1.2, 4.0)])
    lo = np.array([0.8, -0.02, 0.003, 0.005, 0.001, 0.005, Tp0 - P0 / 2, Ts0 - P0 / 2, 1.2, 1.2])
    hi = np.array([1.2, 0.02, 0.75, 0.3, 0.65, 0.3, Tp0 + P0 / 2, Ts0 + P0 / 2, 4.0, 4.0])
    mask = np.ones(len(t), bool)
    res = None
    for it in range(3):
        def fun_masked(th):
            return model(th, t[mask], texp, tref) - y[mask]

        res = least_squares(fun_masked, theta0, bounds=(lo, hi), x_scale="jac", max_nfev=4000)
        r = res.fun
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
        good = np.abs(r - np.median(r)) < clip * max(sig, 1e-6)
        if it < 2:
            idx = np.where(mask)[0][good]
            mask = np.zeros(len(t), bool)
            mask[idx] = True
            # re-centre bounds around solution
            theta0 = res.x.copy()
            P_c = P0
            for k in (6, 7):
                theta0[k] = res.x[k] + ((theta0[k] - res.x[k] + P_c / 2) % P_c) - P_c / 2
            lo[6], hi[6] = theta0[6] - P_c / 2, theta0[6] + P_c / 2
            lo[7], hi[7] = theta0[7] - P_c / 2, theta0[7] + P_c / 2
    th = res.x
    r = res.fun
    n_used = int(mask.sum())
    n_clip = int(len(t) - n_used)
    chi2 = float(np.sum(r ** 2))
    dof = max(n_used - len(th), 1)
    s2 = chi2 / dof
    J = res.jac
    cov = np.linalg.pinv(J.T @ J) * s2
    err = np.sqrt(np.maximum(np.diag(cov), 0))
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    out = dict(n_used=n_used, n_total=len(t), n_clipped=n_clip, texp_s=texp * 86400,
               tmid=tref, tmin=float(t[mask].min()), tmax=float(t[mask].max()),
               chi2_red=s2, rms_resid=float(np.std(r)), resid_sigma=float(sig),
               b0=float(th[0]), b1=float(th[1]), abs_flux_med=float(scale),
               depth_p=float(th[2] / th[0]), e_depth_p=float(err[2] / th[0]),
               fwhm_p_h=float(2 * th[3] * 24), e_fwhm_p_h=float(2 * err[3] * 24),
               n_p=float(th[8]), depth_s=float(th[4] / th[0]), e_depth_s=float(err[4] / th[0]),
               fwhm_s_h=float(2 * th[5] * 24), e_fwhm_s_h=float(2 * err[5] * 24),
               n_s=float(th[9]),
               T_p=float(th[6]), e_T_p=float(err[6]),
               T_s=float(th[7]), e_T_s=float(err[7]),
               phase_sep=float(((th[7] - th[6]) / P0) % 1.0),
               success=bool(res.success), message=str(res.message))
    return out, res


def load_dataset(dataset, sector):
    """Return dict t, flux, texp (d), provenance, quality mask description."""
    if dataset.startswith("cut"):
        rad = dataset.split("_r")[1]
        z = np.load(D / "phot" / f"cut_s{sector:04d}_r{rad}.npz")
        t = np.asarray(z["t"], float)
        f = np.asarray(z["flux"], float)
        q = np.asarray(z["quality"]).astype(np.int64)
        m = (q == 0) & np.isfinite(t) & np.isfinite(f)
        texp = float(np.nanmedian(np.diff(t)))
        return dict(t=t[m], flux=f[m], texp=texp, prov=f"cutout r={rad}", qual="quality==0")
    if dataset.startswith("QLP"):
        h = fits.open(D / "lc" / f"QLP_{sector:04d}.fits", memmap=False)[1].data
        t = np.asarray(h["TIME"], float)
        f = np.asarray(h["SAP_FLUX"], float)
        q = np.asarray(h["QUALITY"]).astype(np.int64)
        m = ((q & QLP_MASK) == 0) & np.isfinite(t) & np.isfinite(f)
        return dict(t=t[m], flux=f[m], texp=float(np.nanmedian(np.diff(t))), prov="QLP SAP",
                    qual="QLP mask (bits 1..4096) ==0")
    if dataset.startswith("TARS"):
        h = fits.open(D / "lc" / f"TARS_{sector:04d}.fits", memmap=False)[1].data
        t = np.asarray(h["TIME"], float)
        f = np.asarray(h["FLUX"], float)
        m = np.isfinite(t) & np.isfinite(f)
        return dict(t=t[m], flux=f[m], texp=float(np.nanmedian(np.diff(t))), prov="TARS",
                    qual="finite only")
    if dataset.startswith("T16"):
        h = fits.open(D / "lc" / f"T16_{sector:04d}.fits", memmap=False)[1].data
        t = np.asarray(h["TMID_BJD"], float)
        f = np.asarray(h["FSV"], float)
        m = np.isfinite(t) & np.isfinite(f)
        return dict(t=t[m], flux=f[m], texp=float(np.nanmedian(np.diff(t))), prov="T16 FSV",
                    qual="finite only")
    if dataset.startswith("TGLC"):
        h = fits.open(D / "lc" / f"TGLC_{sector:04d}.fits", memmap=False)[1].data
        t = np.asarray(h["time"], float)
        f = np.asarray(h["aperture_flux"], float)
        m = np.isfinite(t) & np.isfinite(f)
        return dict(t=t[m], flux=f[m], texp=float(np.nanmedian(np.diff(t))), prov="TGLC aperture",
                    qual="finite only")
    if dataset.startswith("GSFC"):
        h = fits.open(D / "lc" / f"GSFC-ELEANOR-LITE_{sector:04d}.fits", memmap=False)[1].data
        t = np.asarray(h["TIME"], float)
        f = np.asarray(h["CORR_FLUX"], float)
        q = np.asarray(h["QUALITY"]).astype(np.int64)
        m = (q == 0) & np.isfinite(t) & np.isfinite(f)
        return dict(t=t[m], flux=f[m], texp=float(np.nanmedian(np.diff(t))), prov="GSFC-ELEANOR-LITE",
                    qual="quality==0")
    raise KeyError(dataset)
