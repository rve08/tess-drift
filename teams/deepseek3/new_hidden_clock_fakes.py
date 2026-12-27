"""500 fake O-C series per star, same scatter as the real parabola residuals.

Noise is Gaussian, with the empirical per-instrument (ASAS-SN vs TESS)
residual scatter about the best parabola: sigma_i * s_group.  Every fake is
fitted with the same parabola and stretched-orbit search (grid + top-point
least_squares refinement) as the real data.
"""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
import new_hidden_clock_lib as L
import new_hidden_clock_orbit as O
from new_hidden_clock_models import PGRID, EGRID, PHIGRID, fit_orbit_refine

TICS = [373241833, 351246771, 22042280, 152177726, 79180548, 380393525, 130734172, 92628769]
NFAKE = 500


def main():
    d = pd.read_csv(L.TEAM / "new_hidden_clock_oc_unwrapped.csv")
    models = pd.read_csv(L.TEAM / "new_hidden_clock_models.csv").set_index("tic")
    summary = []
    for tic in TICS:
        t0 = time.time()
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        tmean = t.mean()
        sw = 1.0 / sig
        _, cp, _, cop = O.fit_linear_models(t, y, sig, ist)
        ypar = O.model_baseline(t, cop, tmean, ist, True)
        resid = y - ypar
        sgroup = np.ones(len(t))
        for grp in (0.0, 1.0):
            mask = ist == grp
            if mask.sum() > 0:
                sgroup[mask] = np.sqrt(np.mean((resid[mask] / sig[mask]) ** 2))
        print(tic, "N", len(t), "par chi2", round(cp, 1), "group scales",
              "ASASSN", round(float(sgroup[ist == 0][0]), 2) if (ist == 0).any() else None,
              "TESS", round(float(sgroup[ist == 1][0]), 2) if (ist == 1).any() else None,
              flush=True)
        rng = np.random.default_rng(20261225 + tic)
        noise = rng.normal(size=(NFAKE, len(t))) * (sig * sgroup)[None, :]
        Yf = ypar[None, :] + noise
        Yw = Yf * sw[None, :]
        # parabola chi2 for every fake
        Apar = O.design_baseline(t, ist, True)
        Qpar = O.project_out(Apar, sw)
        chi2_par = np.sum(Yw ** 2, axis=1) - np.sum((Yw @ Qpar) ** 2, axis=1)
        # orbit grid
        A = O.design_baseline(t, ist, False)
        Q = O.project_out(A, sw)
        Yperp = Yw - (Yw @ Q) @ Q.T
        sserF = np.sum(Yperp ** 2, axis=1)
        best_grid, best_idx = O.orbit_grid_fakes(t, Yperp, sig, ist, PGRID, EGRID, PHIGRID, sserF, Q)
        dchi_grid = chi2_par - best_grid
        # refine the best grid point for each fake
        rows = []
        for f in range(NFAKE):
            ip, ie, iph = best_idx[f]
            P0, e0, phi0 = PGRID[ip], EGRID[ie], PHIGRID[iph]
            r = fit_orbit_refine(t, Yf[f], sig, ist, P0, e0, phi0)
            if r is None:
                chi2_ref = np.nan; Pr = np.nan; er = np.nan; ok = False
            else:
                chi2_ref = r["chi2"]; Pr = r["P"]; er = r["e"]; ok = r["success"]
            rows.append(dict(fake=f, chi2_par=float(chi2_par[f]), best_grid_chi2=float(best_grid[f]),
                             dchi2_grid=float(dchi_grid[f]), chi2_ref=float(chi2_ref),
                             dchi2_ref=float(chi2_par[f] - chi2_ref) if np.isfinite(chi2_ref) else np.nan,
                             P=Pr, e=er, grid_P=float(P0), grid_e=float(e0), ok=bool(ok)))
        ff = pd.DataFrame(rows)
        ff.to_csv(L.TEAM / f"new_hidden_clock_fakes_{tic}.csv", index=False)
        real = float(models.loc[tic, "dchi2_orbit_par"])
        ge = int((ff.dchi2_ref >= real).sum())
        ggrid = int((ff.dchi2_grid >= real).sum())
        row = dict(tic=tic, nfake=NFAKE, real_dchi2=real,
                   p_ge=(ff.dchi2_ref >= real).mean(), n_ge=ge,
                   p_ge_grid=(ff.dchi2_grid >= real).mean(),
                   fake_dchi2_median=float(ff.dchi2_ref.median()),
                   fake_dchi2_p95=float(ff.dchi2_ref.quantile(0.95)),
                   fake_dchi2_max=float(ff.dchi2_ref.max()),
                   fake_frac_positive=float((ff.dchi2_ref > 0).mean()),
                   real_rank=np.sum(ff.dchi2_ref < real) + 1,
                   real_grid=float(models.loc[tic, "chi2_par"] - models.loc[tic, "grid_best_chi2"]),
                   p_ge_grid_on_realgrid=float((ff.dchi2_grid >= models.loc[tic, "chi2_par"] - models.loc[tic, "grid_best_chi2"]).mean()),
                   seconds=round(time.time() - t0, 1))
        summary.append(row)
        print("   p(ref>=real)", ge, "/", NFAKE, "median", round(row["fake_dchi2_median"], 1),
              "p95", round(row["fake_dchi2_p95"], 1), "max", round(row["fake_dchi2_max"], 1),
              "time", row["seconds"], flush=True)
        pd.DataFrame(summary).to_csv(L.TEAM / "new_hidden_clock_fakes_summary.csv", index=False)
    print("DONE")


if __name__ == "__main__":
    main()
