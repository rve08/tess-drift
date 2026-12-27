"""Fit line, parabola and stretched light-time orbit to the nine O-C series.

Saves teams/deepseek/clock_nine_models.csv (one row per star).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import new_hidden_clock_orbit as O
import new_hidden_clock_lib as L

TICS = [373241833, 351246771, 22042280, 152177726, 79180548, 380393525, 130734172, 92628769]
PGRID = np.geomspace(300.0, 6000.0, 90)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)


def fit_orbit_refine(t, y, sig, ist, P0, e0, phi0):
    tmean = t.mean()
    c2, co5 = O.orbit_chi2_fixed(t, y, sig, ist, P0, e0, phi0)

    def resid(p):
        P, ee, phi = p[:3]
        x = (t - tmean) / 1000.0
        M = 2 * np.pi * (t - tmean) / P + phi
        E = O.kepler_E(M, ee)
        b1 = np.cos(E) - ee
        b2 = np.sqrt(1 - ee * ee) * np.sin(E)
        cols = [np.ones(len(t)), x]
        if ist is not None:
            cols.append(np.asarray(ist, float))
        cols += [b1, b2]
        A = np.column_stack(cols)
        return (y - A @ p[3:]) / sig

    p0 = np.r_[P0, e0, phi0, co5]
    nlin = len(co5)
    lo = np.r_[300.0, 0.0, phi0 - 4 * np.pi, -np.inf * np.ones(nlin)]
    hi = np.r_[6000.0, 0.85, phi0 + 4 * np.pi, np.inf * np.ones(nlin)]
    try:
        sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=300, xtol=1e-11, ftol=1e-11)
        chi2 = float(sol.fun @ sol.fun)
        x = sol.x
        J = sol.jac
        try:
            cov = np.linalg.inv(J.T @ J)
            cov = cov * max(1.0, chi2 / max(1, len(t) - len(p0)))
            err = np.sqrt(np.maximum(np.diag(cov)[:3], 0))
        except Exception:
            err = np.full(3, np.nan)
        return dict(chi2=chi2, P=float(x[0]), e=float(x[1]), phi=float(x[2]),
                    co=x[3:].copy(), P_err=float(err[0]), e_err=float(err[1]), phi_err=float(err[2]),
                    success=bool(sol.success), nfev=int(sol.nfev))
    except Exception as ex:
        return None


def select_starts(chi2grid, nstart=12):
    """Top distinct grid points (by P) to refine."""
    nP, ne, nphi = chi2grid.shape
    flat = chi2grid.ravel()
    order = np.argsort(flat)
    picks = []
    for idx in order[:2000]:
        ip, ie, iph = np.unravel_index(idx, chi2grid.shape)
        P = PGRID[ip]
        if any(abs(np.log(P / picks[j][0])) < 0.05 for j in range(len(picks))):
            continue
        picks.append((P, EGRID[ie], PHIGRID[iph], flat[idx]))
        if len(picks) >= nstart:
            break
    return picks


def physical_from_fit(fit, t, ist):
    """Convert linear C,D to light-time parameters."""
    P, e, phi = fit["P"], fit["e"], fit["phi"]
    co = fit["co"]
    # co = [const, slope, tessoffset, C, D]
    C, D = co[-2], co[-1]
    K = float(np.sqrt(C * C + (D / np.sqrt(1 - e * e)) ** 2))
    om = float(np.arctan2(C, D / np.sqrt(1 - e * e)))  # sinw ~ C, sqrt(1-e2)cosw ~ D
    # dense orbit for max/min and dates
    g = np.linspace(0, 2 * np.pi, 200001)
    E = O.kepler_E(g, e)
    z = C * (np.cos(E) - e) + D * np.sqrt(1 - e * e) * np.sin(E)
    imax, imin = int(np.argmax(z)), int(np.argmin(z))
    # times of those anomalies; M = g = 2pi(t-tmean)/P + phi
    tmean = t.mean()
    # use M grid values g; solve t
    tmax = tmean + (g[imax] - phi) * P / (2 * np.pi)
    tmin = tmean + (g[imin] - phi) * P / (2 * np.pi)
    tperi = tmean - phi * P / (2 * np.pi)
    # put times in the observed timespan by adding whole periods
    def near_period(x, tref):
        return x + np.round((tref - x) / P) * P
    return dict(K_s=K, omega_deg=np.degrees(om) % 360.0,
                semi_range_s=0.5 * float(z.max() - z.min()),
                zmax=float(z.max()), zmin=float(z.min()),
                t_peri_near=float(near_period(tperi, np.median(t))),
                t_maxdelay_near=float(near_period(tmax, np.median(t))),
                t_mindelay_near=float(near_period(tmin, np.median(t))),
                t_peri_mod=float(tperi % P), t_maxdelay_mod=float(tmax % P))


def main():
    d = pd.read_csv(L.TEAM / "new_hidden_clock_oc_unwrapped.csv")
    rows = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        cl, cp, col, cop = O.fit_linear_models(t, y, sig, ist)
        chi2grid, prep = O.orbit_grid_real(t, y, sig, ist, PGRID, EGRID, PHIGRID)
        starts = select_starts(chi2grid, 12)
        refs = []
        for P0, e0, phi0, cg in starts:
            r = fit_orbit_refine(t, y, sig, ist, P0, e0, phi0)
            if r:
                refs.append(r)
        refs = sorted(refs, key=lambda r: r["chi2"])
        best = refs[0]
        # best distinct-P alternative
        alt = None
        for r in refs[1:]:
            if abs(np.log(r["P"] / best["P"])) > 0.10:
                alt = r
                break
        if alt is None:
            # also look in the grid for best distant P if refinement gave only one family
            ip = int(np.argmin(np.abs(PGRID - best["P"])))
            mask = np.abs(np.log(PGRID / best["P"])) > 0.10
            sub = chi2grid[mask]
            if sub.size:
                j = np.unravel_index(np.argmin(sub), sub.shape)
                ip2 = np.where(mask)[0][j[0]]
                P0, e0, phi0 = PGRID[ip2], EGRID[j[1]], PHIGRID[j[2]]
                r = fit_orbit_refine(t, y, sig, ist, P0, e0, phi0)
                if r:
                    alt = r
        ph = physical_from_fit(best, t, ist)
        n = len(t)
        k_line, k_par, k_orb = 3, 4, 8
        dchi = cp - best["chi2"]
        dbic = dchi - (k_orb - k_par) * np.log(n)
        row = dict(
            tic=tic, n= n, n_tess=int(ist.sum()), n_asassn=int((ist == 0).sum()),
            chi2_line=cl, chi2_par=cp, chi2_orb=best["chi2"],
            dchi2_orbit_par=float(dchi), dBIC_orbit_par=float(dbic),
            chi2red_line=cl / (n - k_line), chi2red_par=cp / (n - k_par),
            chi2red_orb=best["chi2"] / (n - k_orb),
            P_out=best["P"], P_out_err=best["P_err"], e=best["e"], e_err=best["e_err"],
            phi0=best["phi"], phi0_err=best["phi_err"],
            **ph,
            alt_P=float(alt["P"]) if alt else np.nan,
            alt_e=float(alt["e"]) if alt else np.nan,
            alt_chi2=float(alt["chi2"]) if alt else np.nan,
            alt_dchi2_vs_best=float(alt["chi2"] - best["chi2"]) if alt else np.nan,
            grid_best_chi2=float(chi2grid.min()),
            grid_best_P=float(PGRID[np.unravel_index(np.argmin(chi2grid), chi2grid.shape)[0]]),
            n_starts=len(starts),
        )
        rows.append(row)
        print(tic, "N", n, "line", round(cl, 1), "par", round(cp, 1), "orb", round(best["chi2"], 1),
              "dchi2", round(dchi, 1), "P", round(best["P"], 1), "e", round(best["e"], 3),
              "K", round(ph["K_s"], 0), "alt P", round(row["alt_P"], 1) if alt else None,
              flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(L.TEAM / "new_hidden_clock_models.csv", index=False)
    print("WROTE new_hidden_clock_models.csv")


if __name__ == "__main__":
    main()
