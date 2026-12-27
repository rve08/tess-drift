"""TESS-only preliminary orbit fits to the new targets' eclipse clocks.

Uses the same models as new_hidden_clock_models.py but without the TESS
nuisance offset (all points are TESS).  Saves new_hidden_tess_models.csv.
The definitive clock model includes ASAS-SN and TESS.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import new_hidden_clock_orbit as O
from new_hidden_clock_models import (EGRID, PGRID, PHIGRID, fit_orbit_refine,
                                     select_starts, physical_from_fit)

TEAM = __import__("pathlib").Path(__file__).resolve().parent
TICS = ["373241833", "351246771", "22042280", "152177726",
        "79180548", "380393525", "130734172", "92628769"]


def main():
    d = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
    d = d[d.instrument == "TESS"].copy()
    rows = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        n = len(g)
        if n < 3:
            print(tic, "only", n, "TESS points - cannot fit a lap")
            continue
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = None
        cl, cp, col, cop = O.fit_linear_models(t, y, sig, ist)
        chi2grid, prep = O.orbit_grid_real(t, y, sig, ist, PGRID, EGRID, PHIGRID)
        starts = select_starts(chi2grid, 12)
        refs = []
        for P0, e0, phi0, cg in starts:
            r = fit_orbit_refine(t, y, sig, ist, P0, e0, phi0)
            if r:
                refs.append(r)
        if not refs:
            print(tic, "no refined fit")
            continue
        refs = sorted(refs, key=lambda r: r["chi2"])
        best = refs[0]
        alt = None
        for r in refs[1:]:
            if abs(np.log(r["P"] / best["P"])) > 0.10:
                alt = r
                break
        ph = physical_from_fit(best, t, ist)
        k_line, k_par, k_orb = 2, 3, 7
        dchi = cp - best["chi2"]
        dbic = dchi - (k_orb - k_par) * np.log(n)
        row = dict(tic=tic, n=n, chi2_line=cl, chi2_par=cp, chi2_orb=best["chi2"],
                   dchi2_orbit_par=float(dchi), dBIC_orbit_par=float(dbic),
                   P_out=best["P"], P_out_err=best["P_err"], e=best["e"], e_err=best["e_err"],
                   phi0=best["phi"], phi0_err=best["phi_err"], **ph,
                   alt_P=float(alt["P"]) if alt else np.nan,
                   alt_e=float(alt["e"]) if alt else np.nan,
                   alt_chi2=float(alt["chi2"]) if alt else np.nan,
                   alt_dchi2_vs_best=float(alt["chi2"] - best["chi2"]) if alt else np.nan)
        rows.append(row)
        print(tic, "N", n, "line", round(cl, 1), "par", round(cp, 1), "orb", round(best["chi2"], 1),
              "dchi2", round(dchi, 1), "P", round(best["P"], 2), "e", round(best["e"], 3),
              "altP", round(row["alt_P"], 2) if alt else None, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "new_hidden_tess_models.csv", index=False)
    print("WROTE new_hidden_tess_models.csv")


if __name__ == "__main__":
    main()
