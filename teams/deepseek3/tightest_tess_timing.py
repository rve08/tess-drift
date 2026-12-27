"""Job 30-ds3-a: own TESS sector-70 eclipse timing of TIC 376904498.

Whole-orbit empirical template + one time shift per orbit cycle, iterated.
SPOC 120 s PDCSAP, QUALITY==0.  Output: per-cycle shifts, polynomial fits
(linear ephemeris, curvature), predicted light-time curvature from the Gaia
RV orbit.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
FITS = TEAM / "cache" / "tightest" / "tess" / "SPOC_s0070.fits"
P0 = 0.2785404606517833
KMAX = 24
T_REF = 3220.0
MIN_PTS = 50


def load():
    d = fits.open(FITS)[1].data
    q = np.asarray(d["QUALITY"], int)
    t = np.asarray(d["TIME"], float)
    y = np.asarray(d["PDCSAP_FLUX"], float)
    e = np.asarray(d["PDCSAP_FLUX_ERR"], float)
    m = (q == 0) & np.isfinite(t) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    return t[m], y[m], e[m]


def fourier_design(phi, K):
    cols = [np.ones_like(phi)]
    for k in range(1, K + 1):
        cols.append(np.cos(2 * np.pi * k * phi))
        cols.append(np.sin(2 * np.pi * k * phi))
    return np.array(cols).T


def fit_template(phi, y, e, K):
    X = fourier_design(phi, K)
    w = 1.0 / e
    coef, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    r = y - X @ coef
    return coef


def eval_template(coef, phi, K):
    X = fourier_design(phi, K)
    return X @ coef


def fit_cycles(t, y, e, coef, K, shift0=None):
    n_all = np.floor((t - T_REF) / P0 + 0.5).astype(int)
    rows = []
    for n in np.unique(n_all):
        sel = n_all == n
        if sel.sum() < MIN_PTS:
            continue
        tt, yy, ee = t[sel], y[sel], e[sel]
        # need both eclipses sampled reasonably: use phase coverage in [0,1)
        tm = tt.mean()
        d0 = 0.0 if shift0 is None else shift0.get(int(n), 0.0)

        def resid(p):
            dt, c, s, g = p
            phi = (tt - T_REF - dt) / P0
            model = c + s * (eval_template(coef, phi, K) - coef[0]) + g * (tt - tm)
            return (yy - model) / ee

        p0 = [d0, float(np.mean(yy)), 1.0, 0.0]
        res = least_squares(
            resid, p0, bounds=([-0.01, -np.inf, 0.2, -np.inf], [0.01, np.inf, 3.0, np.inf]),
            max_nfev=100, diff_step=1e-6, x_scale=[0.001, 10, 0.1, 1e-3],
        )
        J = res.jac
        dof = len(tt) - len(p0)
        # scale covariance by reduced chi2 of this cycle (so formal errors are honest about scatter)
        try:
            cov = np.linalg.inv(J.T @ J) * (2 * res.cost / max(dof, 1))
            sig_dt = float(np.sqrt(cov[0, 0]))
        except Exception:
            sig_dt = np.nan
        rows.append(
            dict(
                cycle=int(n), t_mid=float(tm), n=int(sel.sum()), shift_d=float(res.x[0]),
                shift_s=float(res.x[0] * 86400.0), err_s=float(sig_dt * 86400.0),
                scale=float(res.x[1]), offset=float(res.x[2]), slope=float(res.x[3]),
                chi2red=float(2 * res.cost / max(dof, 1)), success=bool(res.success),
                phase_span=float((tt.max() - tt.min()) / P0),
            )
        )
    return pd.DataFrame(rows)


def align_and_rebuild(t, y, e, shifts, K):
    n_all = np.floor((t - T_REF) / P0 + 0.5).astype(int)
    dt = np.zeros_like(t)
    for _, r in shifts.iterrows():
        dt[n_all == int(r["cycle"])] = r["shift_d"]
    tadj = t - dt
    phi = (tadj - T_REF) / P0
    phi = phi - np.floor(phi)
    coef = fit_template(phi, y, e, K)
    return coef


def fit_poly(shifts):
    t = shifts["t_mid"].to_numpy(float)
    y = shifts["shift_s"].to_numpy(float)
    sig = shifts["err_s"].to_numpy(float)
    tc = t.mean()
    x = t - tc
    out = {}
    for deg in (1, 2):
        X = np.array([x**k for k in range(deg + 1)]).T
        w = 1 / sig
        coef, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
        r = y - X @ coef
        chi2 = np.sum((r / sig) ** 2)
        dof = len(y) - (deg + 1)
        try:
            cov = np.linalg.inv(X.T @ (X / sig[:, None] ** 2)) * (chi2 / dof)
        except Exception:
            cov = np.full((deg + 1, deg + 1), np.nan)
        out[deg] = dict(coef=coef, cov=cov, chi2=chi2, dof=dof, chi2red=chi2 / dof, r=r, x=x)
    return out


def main():
    t, y, e = load()
    print("points", len(t), "span", t.max() - t.min(), "median flux", np.median(y), "median err", np.median(e), flush=True)
    # crude binned estimate of per-point scatter
    phi = ((t - T_REF) / P0) % 1.0
    coef = fit_template(phi, y, e, KMAX)
    mod = eval_template(coef, phi, KMAX)
    r = y - mod
    print("initial template residual std", r.std(), "median err", np.median(e), "chi2red", np.mean((r / e) ** 2), flush=True)

    shifts = None
    for it in range(3):
        s0 = None
        if shifts is not None:
            s0 = dict(zip(shifts["cycle"], shifts["shift_d"]))
        shifts = fit_cycles(t, y, e, coef, KMAX, s0)
        shifts = shifts.sort_values("cycle").reset_index(drop=True)
        print("iteration", it, "cycles", len(shifts), "shift std s", shifts["shift_s"].std(),
              "median err", shifts["err_s"].median(), "chi2red", shifts["chi2red"].median(), flush=True)
        coef = align_and_rebuild(t, y, e, shifts, KMAX)
        phi = ((t - T_REF) / P0)
        mod2 = eval_template(coef, phi - np.floor(phi), KMAX)
        # residual after aligning
        n_all = np.floor((t - T_REF) / P0 + 0.5).astype(int)
        dt = np.zeros_like(t)
        for _, rr in shifts.iterrows():
            dt[n_all == int(rr["cycle"])] = rr["shift_d"]
        phi_adj = (t - dt - T_REF) / P0
        mod2 = eval_template(coef, phi_adj - np.floor(phi_adj), KMAX)
        print("   template residual std", (y - mod2).std(), "chi2red", np.mean(((y - mod2) / e) ** 2), flush=True)

    shifts.to_csv(TEAM / "tightest_tess_times.csv", index=False)

    p = fit_poly(shifts)
    for deg in (1, 2):
        o = p[deg]
        print(f"\npoly deg {deg}: coef {o['coef']}, sigma {np.sqrt(np.diag(o['cov']))}, chi2red {o['chi2red']:.3f} dof {o['dof']}", flush=True)
    # O-C relative to the best linear ephemeris
    o1 = p[1]
    x = o1["x"]
    oc = shifts["shift_s"].to_numpy() - (o1["coef"][0] + o1["coef"][1] * x)
    shifts_out = shifts.copy()
    shifts_out["oc_s"] = oc
    shifts_out["oc_err_s"] = shifts["err_s"]
    shifts_out.to_csv(TEAM / "tightest_tess_oc.csv", index=False)
    print("O-C rms", oc.std(), "range", oc.min(), oc.max(), flush=True)

    # quadratic curvature from deg 2: shift = c0 + c1 x + c2 x^2
    o2 = p[2]
    c2 = o2["coef"][2]
    s_c2 = np.sqrt(o2["cov"][2, 2])
    print(f"curvature c2 = {c2:.5f} +- {s_c2:.5f} s/d^2,  c2/sig = {c2 / s_c2:.2f}", flush=True)

    # predicted curvature from the own Gaia RV sinusoid at P=180.29:
    # v(t)=A cos(wt)+B sin(wt), w=2pi/P; z=integral v dt; delay=z/c.
    A, B, P = 6.1460123, -10.66379394, 180.29
    w = 2 * np.pi / P
    # z(t) = A/w sin(wt) - B/w cos(wt) + const  [km]
    # delay(s) = z(km)/c(km/s) = z/299792.458
    tmid = float(shifts["t_mid"].mean())
    # second derivative of delay w.r.t. t(days): -w^2 z / c ; at tmid evaluate
    Z = A / w * np.sin(w * tmid) - B / w * np.cos(w * tmid)
    curv_pred = -w * w * Z / 299792.458 * 86400.0 * 86400.0  # s per day^2
    print("predicted delay curvature at tmid from RV sinusoid:", curv_pred, "s/d^2")
    # also compute exact predicted delay curve over cycles and fit its quadratic
    tt = shifts["t_mid"].to_numpy(float)
    Zc = A / w * np.sin(w * tt) - B / w * np.cos(w * tt)
    delay_pred = Zc / 299792.458 * 86400.0
    # fit quadratic to predicted delay
    X = np.array([np.ones_like(tt), tt - tmid, (tt - tmid) ** 2]).T
    cp, *_ = np.linalg.lstsq(X, delay_pred, rcond=None)
    print("quadratic fit to predicted delay: c0,c1,c2 =", cp)

    pd.DataFrame(
        [
            dict(kmodel=KMAX, n_cycles=len(shifts), oc_rms_s=float(oc.std()),
                 c2_s_per_d2=float(c2), c2_err=float(s_c2), c2_over_err=float(c2 / s_c2),
                 curv_pred_rv=float(curv_pred), chi2red_quad=float(o2["chi2red"]),
                 chi2red_lin=float(o1["chi2red"])),
        ]
    ).to_csv(TEAM / "tightest_tess_fit.csv", index=False)
    print("saved", flush=True)


if __name__ == "__main__":
    main()
