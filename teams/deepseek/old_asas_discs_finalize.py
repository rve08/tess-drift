"""Assemble final old_asas_discs.csv (best first) and small summary files."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
FOLLOW = CACHE / "followup"


def main():
    sel = pd.read_csv(CACHE / "sample_selected.csv", low_memory=False)
    res = pd.read_csv(CACHE / "results.csv", low_memory=False)
    for c in ["p", "p_date", "p_lap", "S_obs", "depth_mag", "depth_err",
              "depth_flux_pct", "n_in", "n_out", "n_laps_in", "n_laps_positive",
              "n_good"]:
        if c in res.columns:
            res[c] = pd.to_numeric(res[c], errors="coerce")
    res["flag_original"] = res.flag.fillna(False).astype(bool)
    res["strong_original"] = res.strong.fillna(False).astype(bool)
    res["flag_primary"] = ((res.p_lap < 0.01) & (res.depth_mag >= 0.05) &
                           (res.n_laps_in >= 2) & (res.n_laps_positive >= 2))
    res["strong_primary"] = (res.flag_primary & (res.p_lap <= 0.002) &
                             (res.p_date <= 0.02))

    # merge selection metadata with the evaluated result fields
    rextra = [c for c in res.columns if c not in
              ("source_id", "forced_control", "in_top1500", "selection_rank",
               "gaia_ra", "gaia_dec", "gaia_G", "gaia_parallax", "gaia_bp_rp",
               "P0", "sigma_P", "t_conj_J2016_1", "t_conj_J2016_2",
               "sigma_T0_1", "sigma_T0_2")]
    out = sel.merge(res[["source_id"] + rextra], on="source_id", how="left")
    out["status"] = out["status"].fillna("not_fetched")
    out["P0"] = out["period"]
    out["sigma_P"] = out["period_error"]
    for c in ["n_good", "p", "p_date", "p_lap", "S_obs", "depth_mag",
              "depth_err", "depth_flux_pct", "n_in", "n_out", "n_laps_in",
              "n_laps_positive"]:
        if c not in out.columns:
            out[c] = np.nan
    out["flag_original"] = out.flag_original.fillna(False).astype(bool)
    out["strong_original"] = out.strong_original.fillna(False).astype(bool)
    out["flag_primary"] = out.flag_primary.fillna(False).astype(bool)
    out["strong_primary"] = out.strong_primary.fillna(False).astype(bool)
    # best-first: primary flag, strong primary, primary p, S_obs, depth
    out["_status_rank"] = np.where(out.status == "tested", 0,
                                   np.where(out.status == "not_fetched", 2, 1))
    out = out.sort_values(
        ["flag_primary", "strong_primary", "p_lap", "S_obs", "depth_mag",
         "_status_rank", "selection_rank", "source_id"],
        ascending=[False, False, True, False, False, True, True, True],
        na_position="last").reset_index(drop=True)
    out["rank_final"] = np.arange(1, len(out) + 1)
    out.to_csv(TEAM / "old_asas_discs.csv", index=False)

    # files for the not-fetched part
    nf = out[out.status == "not_fetched"].copy()
    nf.to_csv(CACHE / "not_fetched.csv", index=False)

    # top-ten merged follow-up + duration
    fu = pd.read_csv(FOLLOW / "top10_followup.csv", low_memory=False)
    du = pd.read_csv(FOLLOW / "top10_duration.csv", low_memory=False)
    # drop duplicated columns from du before merging
    keepd = ["source_id", "phot_g_mean_mag", "bp_rp", "parallax",
             "tentative_parallax_bias", "parallax_corrected",
             "radius_gspphot", "radius_flame", "mass_gspphot", "mass_flame",
             "m1", "m2", "fluxratio", "Mtot_used_Msun", "Mtot_source",
             "a_AU", "a_Rsun", "R1_used_Rsun", "R2_ms_approx_Rsun",
             "T_normal_MS_days", "T_point_companion_days",
             "T_contact_ceiling_days", "rule_window_days",
             "R_occultor_at_rule_window_Rsun", "R_occ_over_R1",
             "rule_window_over_T_MS"]
    keepd = [c for c in keepd if c in du.columns and c not in fu.columns]
    ft = fu.merge(du[["source_id"] + keepd], on="source_id", how="left")
    ft.to_csv(TEAM / "old_asas_discs_top10.csv", index=False)

    summary = {
        "selected_total": int(len(out)),
        "fetched_rows": int((out.status != "not_fetched").sum()),
        "not_fetched": int((out.status == "not_fetched").sum()),
        "status_counts": {str(k): int(v) for k, v in
                          out.status.value_counts().items()},
        "tested": int((out.status == "tested").sum()),
        "flag_primary": int(out.flag_primary.sum()),
        "flag_original": int(out.flag_original.sum()),
        "strong_primary": int(out.strong_primary.sum()),
        "primary_flags_noncontrol": int((out.flag_primary &
                                          ~out.forced_control.fillna(False).astype(bool)).sum()),
        "date_specific_noncontrol": int((out.flag_primary & (out.p_date <= 0.02) &
                                         ~out.forced_control.fillna(False).astype(bool)).sum()),
        "blend_tested": int(out[out.status == "tested"].blend.fillna(False).astype(bool).sum()),
        "median_n_good_tested": float(out[out.status == "tested"].n_good.median()),
        "no_asas3": out[out.status == "no_asas3"][["source_id", "forced_control"]].to_dict("records"),
    }
    (CACHE / "final_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("\nBest rows:")
    cols = ["rank_final", "source_id", "forced_control", "status", "n_good",
            "P0", "p", "p_lap", "p_date", "S_obs", "depth_mag", "n_laps_in",
            "n_laps_positive", "flag_primary", "flag_original"]
    print(out[out.status == "tested"][cols].head(15).to_string(index=False))


if __name__ == "__main__":
    main()
