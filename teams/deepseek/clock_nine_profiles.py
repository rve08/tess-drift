"""Period profiles (min over e,phi at each P) and best-fit residual checks."""
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_orbit as O
from clock_nine_models import PGRID, EGRID, PHIGRID

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]


def main():
    d = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
    mod = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic")
    profrows = []
    out = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        cg, _ = O.orbit_grid_real(t, y, sig, ist, PGRID, EGRID, PHIGRID)
        prof = cg.min(axis=(1, 2))
        for P, c in zip(PGRID, prof):
            profrows.append(dict(tic=tic, P=P, dchi2=float(c - float(mod.loc[tic, "chi2_orb"]))))
        # local minima in the P profile
        lm = []
        for i in range(len(prof)):
            left = prof[i - 1] if i > 0 else np.inf
            right = prof[i + 1] if i < len(prof) - 1 else np.inf
            if prof[i] <= left and prof[i] <= right:
                lm.append(i)
        lm = sorted(lm, key=lambda i: prof[i])
        # print best local minima with dchi2 > threshold after best
        best = mod.loc[tic]
        P, e, phi = float(best.P_out), float(best.e), float(best.phi0)
        c2, co = O.orbit_chi2_fixed(t, y, sig, ist, P, e, phi)
        r = y - O.orbit_model_full(t, np.r_[P, e, phi, co], t.mean(), ist)
        rmst = float(np.std(r[ist == 1])) if (ist == 1).sum() else np.nan
        rmsa = float(np.std(r[ist == 0]))
        med_t = float(np.median(np.abs(r[ist == 1]) / sig[ist == 1])) if (ist == 1).sum() else np.nan
        med_a = float(np.median(np.abs(r[ist == 0]) / sig[ist == 0]))
        row = dict(tic=tic, chi2_recomputed=float(c2), rms_tess=rmst, rms_asassn=rmsa,
                   med_abs_r_over_sig_tess=med_t, med_abs_r_over_sig_asassn=med_a,
                   local_minima=";".join(f"{PGRID[i]:.0f}:{prof[i]-float(best.chi2_orb):.1f}" for i in lm[:8]))
        out.append(row)
        print(tic, "resid rms tess", round(rmst, 1), "asassn", round(rmsa, 1),
              "med|r|/sig", round(med_t, 2), round(med_a, 2), "minima", row["local_minima"], flush=True)
    pd.DataFrame(profrows).to_csv(L.TEAM / "clock_nine_profile.csv", index=False)
    pd.DataFrame(out).to_csv(L.TEAM / "clock_nine_residuals.csv", index=False)


if __name__ == "__main__":
    main()
