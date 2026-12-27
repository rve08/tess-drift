"""54-ds3-a: build the_35.csv (one row per star, all evidence in one table)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent


def main():
    v = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    g = pd.read_csv(TEAM / "the35_gaia_clock.csv", dtype={"source_id": str})
    t = pd.read_csv(TEAM / "the35_tess_clock.csv", dtype={"source_id": str})
    a = pd.read_csv(TEAM / "the35_band_amplitude.csv", dtype={"source_id": str})
    cb = pd.read_csv(TEAM / "the35_colour_boot.csv", dtype={"source_id": str})
    u = pd.read_csv(TEAM / "the35_uv.csv", dtype={"source_id": str})
    c = pd.read_csv(TEAM / "the35_colour.csv", dtype={"source_id": str})
    orb = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_orbits.csv",
                      dtype={"source_id": str})

    out = v.copy()
    # nearest other catalogue source among the 194 (cross-match check, section V3)
    o = orb[["source_id", "ra", "dec", "parallax"]].copy()
    ra = np.radians(out.ra.to_numpy(float)) if "ra" in out else None
    # (the vet table has no ra/dec; add from the source table)
    src = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_gaia_source.csv",
                      dtype={"source_id": str})
    out = out.merge(src[["source_id", "ra", "dec"]], on="source_id", how="left")

    gcols = ["source_id", "n_gaia", "n_used", "K_harm", "dchi2", "dbic", "scale",
             "scale_err", "P_out_d", "K_lt_s", "best_shift_d"]
    gg = g[gcols].rename(columns={c2: "gaia_" + c2 for c2 in gcols if c2 != "source_id"})
    out = out.merge(gg, on="source_id", how="left")
    tcols = ["source_id", "n_sectors", "chi2_quad", "scale", "scale_err", "dchi2",
             "dbic", "red_chi2_scale", "K_lt_s"]
    tt = t[tcols].rename(columns={c2: "tess_" + c2 for c2 in tcols if c2 != "source_id"})
    out = out.merge(tt, on="source_id", how="left")
    acols = ["source_id", "amp_g", "amp_bp", "amp_rp", "beta3_BP_amp", "beta3_RP_amp"]
    aa = a[acols].rename(columns={c2: "col_" + c2 for c2 in acols if c2 != "source_id"})
    out = out.merge(aa, on="source_id", how="left")
    bcols = ["source_id", "beta3_BP_boot_mean", "beta3_BP_boot_sd",
             "beta3_RP_boot_mean", "beta3_RP_boot_sd",
             "beta3_RP_minus_BP_mean", "beta3_RP_minus_BP_sd", "frac_boot_positive"]
    bb = cb[bcols].rename(columns={c2: "boot_" + c2 for c2 in bcols if c2 != "source_id"})
    out = out.merge(bb, on="source_id", how="left")
    ucols = ["source_id", "nuv_mag", "nuv_err", "fuv_mag", "fuv_err",
             "obs_NUV_minus_G", "nuv_artifact"]
    uu = u[ucols].rename(columns={c2: "galex_" + c2 for c2 in ucols if c2 != "source_id"})
    out = out.merge(uu, on="source_id", how="left")
    # EEM-based per-band shares kept as a second, model-dependent column
    ecols = ["source_id", "beta3_BP", "beta3_RP"]
    ee = c[ecols].rename(columns={"beta3_BP": "eem_beta3_BP",
                                  "beta3_RP": "eem_beta3_RP"})
    out = out.merge(ee, on="source_id", how="left")

    # empirical UV relation: NUV-G vs Teff fitted on the 22 GALEX detections
    det = out[np.isfinite(out.galex_nuv_mag) & (out.galex_nuv_mag > 0)].copy()
    x = (det.Teff_gaia - 5700) / 1000
    co = np.polyfit(x, det.galex_obs_NUV_minus_G if "galex_obs_NUV_minus_G" in det
                    else det.obs_NUV_minus_G, 1)
    out["uv_emp_pred"] = np.polyval(co, (out.Teff_gaia - 5700) / 1000)
    out["uv_excess_emp"] = out.uv_emp_pred - out.galex_obs_NUV_minus_G
    out["uv_emp_sigma"] = np.nan
    # use the rms of the empirical relation (0.39 mag, from the fit on 22) as 1 sigma
    out["uv_excess_sig"] = out.uv_excess_emp / 0.39

    RED_SIG = out.boot_beta3_RP_minus_BP_mean / out.boot_beta3_RP_minus_BP_sd
    out["red_sig"] = RED_SIG

    verdict, why = [], []
    for _, q in out.iterrows():
        if not bool(q.stay):
            vv = []
            if q.weak_orbit:
                vv.append("weak Gaia orbit (signif %s, P %s, relP %s)" %
                          (q.V1_sig, q.V1_long, q.V1_relP))
            if q.evolved:
                vv.append("evolved/giant flag")
            if q.neighbour_flag:
                vv.append("neighbour/TIC-contamination flag")
            verdict.append("OPEN")
            why.append("thrown out: " + "; ".join(vv))
            continue
        if np.isfinite(q.dim1_robust_mag) and q.dim1_robust_mag < 0.10:
            verdict.append("NORMAL AFTER ALL")
            why.append("too-dim margin only %.3f mag, inside the 0.50 mag EEM scatter "
                       "-> not a robust too-dim case" % q.dim1_robust_mag)
        elif np.isfinite(q.red_sig) and q.red_sig > 2:
            verdict.append("TWO RED DWARFS LIKELY")
            why.append("redward third light: beta_RP-beta_BP = %.3f +/- %.3f (%.1f sigma); "
                       "no GALEX UV excess (%.2f mag)" %
                       (q.boot_beta3_RP_minus_BP_mean, q.boot_beta3_RP_minus_BP_sd,
                        q.red_sig, q.uv_excess_emp))
        elif np.isfinite(q.uv_excess_sig) and q.uv_excess_sig > 3:
            verdict.append("WHITE DWARF POSSIBLE")
            why.append("GALEX NUV is %.2f mag brighter than the empirical Teff relation" %
                       q.uv_excess_emp)
        else:
            verdict.append("OPEN")
            why.append("colour/UV/clock not decisive: red score %.1f sigma, UV excess %.2f mag" %
                       (q.red_sig if np.isfinite(q.red_sig) else np.nan, q.uv_excess_emp))
    out["verdict"] = verdict
    out["verdict_reason"] = why
    out.to_csv(TEAM / "the_35.csv", index=False)
    print(out[["rank_right", "source_id", "stay", "dim1_robust_mag", "red_sig",
               "uv_excess_emp", "verdict"]].round(2).to_string(index=False))
    print(out.verdict.value_counts().to_dict())


if __name__ == "__main__":
    main()
