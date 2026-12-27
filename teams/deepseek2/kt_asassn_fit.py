"""48-ds2-0: per-season eclipse depths in ASAS-SN (each band alone).

For each star/band: seasons are runs with gaps <=60 d.  The common-shape TESS
eclipse templates (super-Gaussian, fixed HWHM/exponent from TESS) are folded
with a linear ephemeris whose period P and reference primary time Tref are
refined on the ASAS-SN data alone (profile likelihood, linear depths/baselines
solved exactly).  For 349202681 the secondary ephemeris uses the TESS
primary-secondary separation T_s(t) (quadratic in cycle); for 453535118 the
secondary is at P/2 before the primary.  Outputs asassn_season_fits.csv and
asassn_fit_summary.csv, saving after every band.
"""
from __future__ import annotations
import json, pathlib, sys, time
import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asassn, ROOT
from kt_tess_model import profile

LN2 = np.log(2.0)
OUT1 = ROOT / "asassn_season_fits.csv"
OUT2 = ROOT / "asassn_fit_summary.csv"

CONF = {
    "349202681": dict(P0=9.0407883, T0=2235.51127, T0_S7=1494.15269, sep=[4.058566, -0.0007386, 9.8007e-07],
                      hp=0.1513, pp=4.0, hs=0.1870, ps=4.0, half=False),
    "453535118": dict(P0=3.47624, T0=3072.03181, hp=0.0608, pp=2.55, hs=0.0600, ps=2.55, half=True),
}
GAP = 60.0


def seasons(x):
    t = np.sort(x.btjd.to_numpy(float))
    br = np.where(np.diff(t) > GAP)[0]
    starts = np.r_[t[0], t[br + 1]]
    sid = np.searchsorted(starts, x.btjd.to_numpy(float), side="right") - 1
    return sid, len(starts)


def templates(t, P, Tref, conf, sec_sep_func=None):
    """Return Gp, Gs (normalised peak-1 templates)."""
    xp = ((t - Tref + 0.5 * P) % P) - 0.5 * P
    Gp = profile(xp, conf["hp"], conf["pp"])
    if conf["half"]:
        xs = ((t - (Tref - 0.5 * P) + 0.5 * P) % P) - 0.5 * P
        Gs = profile(xs, conf["hs"], conf["ps"])
    else:
        tp_near = t - xp
        ns7 = (tp_near - conf["T0_S7"]) / P
        c0, c1, c2 = conf["sep"]
        sep = c0 + c1 * ns7 + c2 * ns7 * ns7
        xs = ((t - (tp_near + sep) + 0.5 * P) % P) - 0.5 * P
        Gs = profile(xs, conf["hs"], conf["ps"])
    return Gp, Gs


def design(t, idx, nseason, P, Tref, conf):
    Gp, Gs = templates(t, P, Tref, conf)
    n = len(t)
    cols = []
    for s in range(nseason):
        m = (idx == s).astype(float)
        cols.append(m)
    for s in range(nseason):
        m = (idx == s).astype(float)
        cols.append(m * Gp); cols.append(m * Gs)
    return np.column_stack(cols)


def solve(t, mag, idx, nseason, P, Tref, conf):
    X = design(t, idx, nseason, P, Tref, conf)
    coef, *_ = np.linalg.lstsq(X, mag, rcond=None)
    r = mag - X @ coef
    return coef, r, X


def fit_band(tic, band, clip=5.0):
    conf = CONF[tic]
    d = load_asassn(tic, quality0=True)
    x = d[d.band == band].copy().sort_values("btjd").reset_index(drop=True)
    # robust clip vs OOT scatter: keep mag within -6*mad..+0.3 mag of median
    med = np.median(x.mag); mad = 1.4826 * np.median(np.abs(x.mag - med))
    keep = (x.mag > med - 6 * mad) & (x.mag < med + 0.3)
    x = x[keep].reset_index(drop=True)
    sid, nseason = seasons(x)
    x["sid"] = sid
    # drop tiny seasons (<25 pts)
    counts = x.sid.value_counts()
    good_s = [s for s in range(nseason) if counts.get(s, 0) >= 25]
    x = x[x.sid.isin(good_s)].reset_index(drop=True)
    # reindex seasons
    remap = {s: i for i, s in enumerate(sorted(good_s))}
    x["sid"] = x.sid.map(remap).astype(int)
    nseason = len(good_s)
    t = x.btjd.to_numpy(float); mag = x.mag.to_numpy(float); eb = x.mag_err.to_numpy(float)
    # initial Tref near mid-time: T0 + P0*round((tmid-T0)/P0)
    tmid = float(np.median(t))
    Tref0 = conf["T0"] + conf["P0"] * round((tmid - conf["T0"]) / conf["P0"])
    P0 = conf["P0"]
    # profile objective: chi2 with homoscedastic residuals + slight priors? ground data alone should optimise
    def obj(P, Tref):
        if P <= 0.5 * P0 or P >= 2 * P0:
            return 1e30
        coef, r, X = solve(t, mag, x.sid.to_numpy(int), nseason, P, Tref, conf)
        return float(np.sum(r * r))
    # profile over P: for each trial P optimise the primary reference time
    # (phase) near the TESS-extrapolated time at the data midpoint.
    span = 0.0008 if tic == "453535118" else 0.0003
    step = 2.5e-5 if tic == "453535118" else 2.0e-5
    Nmid = round((tmid - conf["T0"]) / P0)
    best = (obj(P0, Tref0), P0, Tref0)
    for Pt in np.arange(P0 - span, P0 + span + step / 2, step):
        Tref_init = conf["T0"] + Pt * Nmid
        r1 = minimize_scalar(lambda Tr: obj(Pt, Tr), bounds=(Tref_init - 0.3 * Pt, Tref_init + 0.3 * Pt),
                             method="bounded", options=dict(xatol=1e-6))
        if r1.fun < best[0]:
            best = (float(r1.fun), float(Pt), float(r1.x))
    res = minimize(lambda th: obj(th[0], th[1]), [best[1], best[2]], method="Nelder-Mead",
                   options=dict(xatol=1e-8, fatol=1e-8, maxiter=2000, maxfev=4000))
    P, Tref = float(res.x[0]), float(res.x[1])
    # iterate sigma clip on residuals
    mask = np.ones(len(t), bool)
    for it in range(3):
        coef, r, X = solve(t[mask], mag[mask], x.sid.to_numpy(int)[mask], nseason, P, Tref, conf)
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
        newmask = mask.copy()
        newmask[mask] = np.abs(r - np.median(r)) < clip * sig
        if newmask.sum() == mask.sum():
            break
        mask = newmask
        res = minimize(lambda th: obj(th[0], th[1]), [P, Tref], method="Nelder-Mead",
                       options=dict(xatol=1e-8, fatol=1e-8, maxiter=2000, maxfev=4000))
        P, Tref = float(res.x[0]), float(res.x[1])
    # final solve on clipped data
    tt = t[mask]; mm = mag[mask]; sidm = x.sid.to_numpy(int)[mask]
    coef, r, X = solve(tt, mm, sidm, nseason, P, Tref, conf)
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    n, k = len(tt), X.shape[1]
    XtX_inv = np.linalg.pinv(X.T @ X)
    cov = XtX_inv * (np.sum(r * r) / max(n - k, 1))
    err = np.sqrt(np.maximum(np.diag(cov), 0))
    # cov scaled by (n-k)/n etc; sig*2.5 mostly same
    rows = []
    for i, s0 in enumerate(sorted(good_s)):
        sub = x[(x.sid == i)]
        b = coef[i]; eb_ = err[i]
        Ap = coef[nseason + 2 * i]; eAp = err[nseason + 2 * i]
        As = coef[nseason + 2 * i + 1]; eAs = err[nseason + 2 * i + 1]
        # in-eclipse counts (template > 0.5)
        Gp, Gs = templates(sub.btjd.to_numpy(float), P, Tref, conf)
        rows.append(dict(tic=tic, band=band, season=int(s0), sid=i, n=len(sub), t_start=float(sub.btjd.min()), t_end=float(sub.btjd.max()),
                         t_mean=float(sub.btjd.mean()), baseline_mag=float(b), e_baseline=float(eb_),
                         depth_p_mag=float(Ap), e_depth_p_mag=float(eAp), depth_s_mag=float(As), e_depth_s_mag=float(eAs),
                         n_p_half=int((Gp > 0.5).sum()), n_s_half=int((Gs > 0.5).sum()),
                         P=float(P), Tref=float(Tref), resid_mad=float(sig), n_used=int(n), n_clipped=int(n - mask.sum())))
        rows[-1]["depth_p_frac"] = float(1 - 10 ** (-0.4 * Ap))
        rows[-1]["depth_s_frac"] = float(1 - 10 ** (-0.4 * As))
    summ = dict(tic=tic, band=band, P=float(P), Tref=float(Tref), P0=float(P0), resid_mad=float(sig), n_used=int(n), n_total=int(len(x)),
                n_clipped=int(n - mask.sum()), n_seasons=nseason, chi2red=float(np.sum(r * r) / max(n - k, 1)))
    return rows, summ, (coef, err, nseason, good_s, P, Tref)


if __name__ == "__main__":
    allrows = []; allsum = []
    if OUT1.exists():
        allrows = pd.read_csv(OUT1).to_dict("records"); allsum = pd.read_csv(OUT2).to_dict("records")
    for tic in ["349202681", "453535118"]:
        for band in ["g", "V"]:
            if any(s["tic"] == tic and s["band"] == band for s in allsum):
                print("already", tic, band); continue
            rows, summ, _ = fit_band(tic, band)
            allrows += rows; allsum.append(summ)
            pd.DataFrame(allrows).to_csv(OUT1, index=False)
            pd.DataFrame(allsum).to_csv(OUT2, index=False)
            print("== FITTED", tic, band, summ, flush=True)
            for rr in rows:
                print("   season %2d n=%4d np=%2d ns=%2d  depthP=%+.4f+-%.4f (%+.2f%%)  depthS=%+.4f+-%.4f  base=%.4f" % (
                    rr["season"], rr["n"], rr["n_p_half"], rr["n_s_half"], rr["depth_p_mag"], rr["e_depth_p_mag"], rr["depth_p_mag"] * 100,
                    rr["depth_s_mag"], rr["e_depth_s_mag"], rr["baseline_mag"]), flush=True)
    print("saved")
