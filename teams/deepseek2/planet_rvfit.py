"""Own Keplerian fit to Gaia DR4 per-visit RVS speeds at the photometric period.

P is fixed to our own eclipse period.  Free: gamma, K, e, omega, T_peri.
We report e sin(omega) = 'stretch' from Gaia's speeds and compare with the Gaia
DR4 NSS solution where there is one.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import planet_timing as pt

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"
GAIA = OUT / "gaia"


def orbit_rv(t, gamma, K, e, omega, tp, P):
    M = 2 * np.pi * (t - tp) / P
    M = (M + np.pi) % (2 * np.pi) - np.pi
    E = M.copy()
    for _ in range(60):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return gamma + K * (np.cos(nu + omega) + e * np.cos(omega))


def fit_rv(t, v, err, P, e_start=None, omega_start=None, tp_start=None):
    # coarse grid over phase & e for initial
    best = None
    for e0 in (0.05, 0.2, 0.4, 0.6):
        for om in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            for ph in np.linspace(0, 1, 24, endpoint=False):
                tp = t.min() + ph * P
                # linear fit gamma,K at fixed e,omega,tp
                e = e0
                f = orbit_rv(t, 0.0, 1.0, e, om, tp, P) - 0.0
                # orbit_rv with gamma=0 K=1 returns shape plus e cosw constant
                X = np.c_[np.ones_like(t), f]
                w = 1 / err
                q, *_ = np.linalg.lstsq(X * w[:, None], v * w, rcond=None)
                r = (v - X @ q) / err
                s = r @ r
                if best is None or s < best[0]:
                    best = (s, q[0], q[1], e, om, tp)
    s, gamma, K, e, om, tp = best
    if K < 0:
        K = -K
        om = (om + np.pi) % (2 * np.pi)
        tp = tp + P / 2
    x0 = np.array([gamma, abs(K), e, om, tp])

    def resid(p):
        return (v - orbit_rv(t, p[0], p[1], p[2], p[3], p[4], P)) / err

    lo = [-500, 0.0, 0.0, -4 * np.pi, t.min() - P]
    hi = [500, 500.0, 0.95, 6 * np.pi, t.max() + P]
    try:
        res = least_squares(resid, x0, bounds=(lo, hi), max_nfev=20000)
        p = res.x
        chi2 = float(np.sum(res.fun ** 2) + 0) if False else float(np.sum(res.fun ** 2))
        # covariance from Jacobian
        J = res.jac
        dof = max(1, len(t) - len(p))
        s2 = chi2 / dof
        try:
            cov = np.linalg.pinv(J.T @ J) * s2
            perr = np.sqrt(np.diag(cov))
        except Exception:
            perr = np.full(len(p), np.nan)
        return dict(gamma=p[0], gamma_err=perr[0], K=p[1], K_err=perr[1],
                    e=p[2], e_err=perr[2], omega=p[3], omega_err=perr[3],
                    tp=p[4], chi2=chi2, dof=dof, s2=float(s2),
                    rms=float(np.std(v - orbit_rv(t, *p, P))))
    except Exception as exc:  # noqa: BLE001
        print("fit fail", repr(exc)[:200])
        return None


def phot_period(tic):
    """P from our best/clean eclipse times (shared, p+s offsets)."""
    d = pd.read_csv(OUT / "planet_times_all.csv")
    g = d[(d.tic == tic) & (d.kind == "clean")]
    if len(g) < 4:
        g = d[(d.tic == tic) & (d.kind == "best")]
    n = g.cycle.to_numpy(float)
    y = g.time_btjd.to_numpy(float)
    sig = np.maximum(g.err_seconds.to_numpy(float), 1.0)
    X = np.c_[np.ones(len(g)), (g.type == "s").astype(float), n]
    w = 1 / sig ** 2
    A = X * w[:, None]
    q, *_ = np.linalg.lstsq(X.T @ A, A.T @ y, rcond=None)
    cov = np.linalg.pinv(X.T @ A)
    return float(q[2]), float(np.sqrt(cov[2, 2]))


def main():
    rows = []
    for tic in pt.STARS:
        f = GAIA / f"{tic}_RVS_SINGLE.csv"
        if not f.exists():
            print(tic, "no RVS file", flush=True)
            continue
        d = pd.read_csv(f)
        flag = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
        nvalid = int(flag.sum())
        use = flag if nvalid >= 5 else np.ones(len(d), bool)
        q = d[use].copy()
        v = pd.to_numeric(q["radial_velocity"], errors="coerce").to_numpy(float)
        er = pd.to_numeric(q["radial_velocity_error"], errors="coerce").to_numpy(float)
        t = q["obs_time_rv"].to_numpy(float)
        m = np.isfinite(v) & np.isfinite(er) & (er > 0)
        t, v, er = t[m], v[m], er[m]
        er = np.maximum(er, 0.1)
        P, Perr = phot_period(tic)
        print("=====", tic, "N", len(t), "validflag", nvalid, "P_phot", P, "+-", Perr,
              "vstd", round(float(np.std(v)), 2), flush=True)
        if len(t) < 5:
            continue
        r = fit_rv(t, v, er, P)
        if r is None:
            continue
        esinw = r["e"] * np.sin(r["omega"])
        ecosw = r["e"] * np.cos(r["omega"])
        r.update(tic=tic, n=len(t), n_valid_flag=nvalid, P=P, P_err=Perr,
                 esinw=esinw, ecosw=ecosw, used_invalid_flag=(nvalid < 5))
        rows.append(r)
        print({k: (round(vv, 4) if isinstance(vv, (float, np.floating)) else vv)
               for k, vv in r.items() if k != "tic"}, flush=True)
    if rows:
        pd.DataFrame(rows).to_csv(OUT / "planet_rvfit.csv", index=False)
        print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    main()
