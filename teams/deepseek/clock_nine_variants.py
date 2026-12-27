"""Additional checks: (a) best different-P grid local minimum, (b) fits
without the free TESS zero-point offset."""
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_orbit as O
from clock_nine_models import PGRID, EGRID, PHIGRID, select_starts, fit_orbit_refine, physical_from_fit

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]


def main():
    d = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
    mod = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic")
    rows = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        bestP = float(mod.loc[tic, "P_out"])
        # (a) alternative-P grid minimum
        cg, prep = O.orbit_grid_real(t, y, sig, ist, PGRID, EGRID, PHIGRID)
        ipbest = int(np.argmin(np.abs(PGRID - bestP)))
        mask = np.abs(np.log(PGRID / PGRID[ipbest])) > 0.10
        sub = cg[mask]
        j = np.unravel_index(np.argmin(sub), sub.shape)
        ipalt = np.where(mask)[0][j[0]]
        alt_chi2 = float(sub[j])
        alt_P = float(PGRID[ipalt]); alt_e = float(EGRID[j[1]]); alt_phi = float(PHIGRID[j[2]])
        # (b) no TESS offset variant: line, parabola, orbit
        cl0, cp0, _, _ = O.fit_linear_models_none(t, y, sig) if hasattr(O, "fit_linear_models_none") else (None, None, None, None)
        if cl0 is None:
            cl0 = O.weighted_chi2(O.design_baseline(t, None, False), y, sig)
            cp0 = O.weighted_chi2(O.design_baseline(t, None, True), y, sig)
        cg0, _ = O.orbit_grid_real(t, y, sig, None, PGRID, EGRID, PHIGRID)
        starts0 = select_starts(cg0, 8)
        refs0 = []
        for P0, e0, phi0, cgv in starts0:
            r = fit_orbit_refine(t, y, sig, None, P0, e0, phi0)
            if r:
                refs0.append(r)
        refs0 = sorted(refs0, key=lambda r: r["chi2"])
        b0 = refs0[0]
        row = dict(tic=tic,
                   alt_P_grid=alt_P, alt_e_grid=alt_e, alt_chi2_grid=alt_chi2,
                   alt_dchi2_vs_best_grid=alt_chi2 - float(mod.loc[tic, "chi2_orb"]),
                   alt_dchi2_vs_bestP_grid=alt_chi2 - float(cg.min()),
                   chi2_line_nooff=cl0, chi2_par_nooff=cp0, chi2_orb_nooff=b0["chi2"],
                   dchi2_orbit_par_nooff=cp0 - b0["chi2"], P_nooff=b0["P"], e_nooff=b0["e"],
                   K_nooff=physical_from_fit(b0, t, None)["K_s"])
        rows.append(row)
        print(tic, "alt P", round(alt_P, 1), "dchi2", round(row["alt_dchi2_vs_best_grid"], 1),
              "| nooff line", round(cl0, 1), "par", round(cp0, 1), "orb", round(b0["chi2"], 1),
              "dchi2", round(cp0 - b0["chi2"], 1), "P", round(b0["P"], 1), "e", round(b0["e"], 3),
              flush=True)
    pd.DataFrame(rows).to_csv(L.TEAM / "clock_nine_variants.csv", index=False)


if __name__ == "__main__":
    main()
