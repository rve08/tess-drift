"""TESS-only eclipse-clock orbit fits for the next-hidden targets (300-20000 d)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import new_hidden_clock_orbit as O

TEAM = pathlib.Path(__file__).resolve().parent
TGT = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
PGRID = np.geomspace(300.0, 20000.0, 110)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)


def fit_orbit_refine(t, y, sig, P0, e0, phi0):
    tmean = t.mean()
    c2, co5 = O.orbit_chi2_fixed(t, y, sig, None, P0, e0, phi0)

    def resid(p):
        P, ee, phi = p[:3]
        x = (t - tmean) / 1000.0
        M = 2 * np.pi * (t - tmean) / P + phi
        E = O.kepler_E(M, ee)
        b1 = np.cos(E) - ee
        b2 = np.sqrt(1 - ee * ee) * np.sin(E)
        A = np.column_stack([np.ones(len(t)), x, b1, b2])
        return (y - A @ p[3:]) / sig

    p0 = np.r_[P0, e0, phi0, co5]
    lo = np.r_[300.0, 0.0, phi0 - 4 * np.pi, -np.inf * np.ones(len(co5))]
    hi = np.r_[20000.0, 0.85, phi0 + 4 * np.pi, np.inf * np.ones(len(co5))]
    try:
        sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=300, xtol=1e-11, ftol=1e-11)
        chi2 = float(sol.fun @ sol.fun)
        J = sol.jac
        try:
            cov = np.linalg.inv(J.T @ J) * max(1.0, chi2 / max(1, len(t) - len(p0)))
            err = np.sqrt(np.maximum(np.diag(cov)[:3], 0))
        except Exception:
            err = np.full(3, np.nan)
        return dict(chi2=chi2, P=float(sol.x[0]), e=float(sol.x[1]), phi=float(sol.x[2]),
                    co=sol.x[3:].copy(), P_err=float(err[0]), e_err=float(err[1]),
                    phi_err=float(err[2]), success=bool(sol.success))
    except Exception:
        return None


def select_starts(chi2grid, nstart=12):
    flat = chi2grid.ravel()
    order = np.argsort(flat)
    picks = []
    for idx in order[:3000]:
        ip, ie, iph = np.unravel_index(idx, chi2grid.shape)
        P = PGRID[ip]
        if any(abs(np.log(P / p[0])) < 0.05 for p in picks):
            continue
        picks.append((P, EGRID[ie], PHIGRID[iph], flat[idx]))
        if len(picks) >= nstart:
            break
    return picks


def main():
    d = pd.read_csv(TEAM / "knh_clock_oc_unwrapped.csv", dtype={"tic": str})
    d = d[d.instrument == "TESS"].copy()
    rows = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        n = len(g)
        if n < 4:
            print(tic, "only", n, "TESS points")
            rows.append(dict(tic=tic, n=n))
            continue
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        cl, cp, col, cop = O.fit_linear_models(t, y, sig, None)
        grid, prep = O.orbit_grid_real(t, y, sig, None, PGRID, EGRID, PHIGRID)
        refs = []
        for P0, e0, phi0, cg in select_starts(grid, 12):
            r = fit_orbit_refine(t, y, sig, P0, e0, phi0)
            if r:
                refs.append(r)
        refs = sorted(refs, key=lambda r: r["chi2"])
        best = refs[0]
        alt = None
        for r in refs[1:]:
            if abs(np.log(r["P"] / best["P"])) > 0.10:
                alt = r
                break
        dchi = cp - best["chi2"]
        # orbit has 5 extra params over line baseline (const,slope)
        dbic = dchi - 5 * np.log(n)
        tmean = t.mean()
        tperi = tmean - best["phi"] * best["P"] / (2 * np.pi)
        tperi += np.round((tmean - tperi) / best["P"]) * best["P"]
        rows.append(dict(tic=tic, n=n, chi2_line=cl, chi2_par=cp, chi2_orbit=best["chi2"],
                         dchi2_orbit_par=float(dchi), dBIC_orbit_par=float(dbic),
                         P=best["P"], P_err=best["P_err"], e=best["e"], e_err=best["e_err"],
                         phi=best["phi"], phi_err=best["phi_err"], t_peri=float(tperi),
                         alt_P=alt["P"] if alt else np.nan, alt_e=alt["e"] if alt else np.nan,
                         alt_dchi2=alt["chi2"] - best["chi2"] if alt else np.nan,
                         chi2red_orbit=best["chi2"] / max(1, n - 7), dof=max(0, n - 7)))
        print(tic, "N", n, "line %.1f par %.1f orb %.1f dchi2 %.1f P %.1f e %.3f altP %.1f dchi2 %.1f dof %d"
              % (cl, cp, best["chi2"], dchi, best["P"], best["e"],
                 alt["P"] if alt else np.nan, alt["chi2"] - best["chi2"] if alt else np.nan,
                 n - 7), flush=True)
        pd.DataFrame(rows).to_csv(TEAM / "knh_tess_models.csv", index=False)
    print("WROTE knh_tess_models.csv")


if __name__ == "__main__":
    main()
