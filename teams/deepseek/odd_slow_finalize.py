"""68-ds-a: final deliverable table."""
from __future__ import annotations
import pathlib
import numpy as np, pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"


def main():
    d = pd.read_csv(OUT / "odd_slow_recheck.csv", low_memory=False)
    sap = pd.read_csv(OUT / "odd_slow_sap_s4.csv")
    # odd_slow_recheck.csv already carries R_imp_corr in R_sun (multiplied by 215.032 once)
    d["S1c"] = (d["R_imp_corr"] > 2 * d["R_allow_corr"]).fillna(False)
    if "S4c_sap" in d.columns:
        d = d.drop(columns=[c for c in ("S4c_sap", "sap_depth", "sap_z") if c in d.columns])
    d = d.merge(sap[["rank_all", "S4c_sap", "sap_depth", "sap_z"]], on="rank_all", how="left")
    d["S4c_sap"] = d["S4c_sap"].fillna(False).astype(bool)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False)
    d = d.merge(sga[["source_id", "inclination_error"]].drop_duplicates("source_id"),
                on="source_id", how="left")
    d.to_csv(OUT / "odd_slow_recheck.csv", index=False)
    d["literal_S_flag_corr"] = d["strange_corr"].fillna(False).astype(bool)
    d["S2c_lead"] = d["S2c"].fillna(False).astype(bool)
    d["S3c_retracted"] = d["S3c"].fillna(False).astype(bool)
    cols = ["rank_all", "source_id", "tic", "ra", "dec", "g_median", "P_slow", "P_eb",
            "eccentricity", "inclination_nss", "inclination_error", "m1", "m2", "fluxratio",
            "rad", "Teff", "logg", "status", "slow_multi", "slow_gaia_date", "phase_match",
            "anch_match", "s_z", "s_depth", "s_phase", "s_width", "s_ncyc", "f_z",
            "f_depth", "f_ncyc", "f_present", "sec_present", "sec_in_window_z",
            "sec_in_window_depth", "geom_must", "geom_b_rsun", "geom_sum_rsun",
            "T14_full_d", "R_imp_corr", "R_allow_corr", "S1c", "S2c", "S3c", "S4c",
            "S4c_sap", "sap_depth", "sap_z", "literal_S_flag_corr", "S2c_lead",
            "S3c_retracted", "npts", "nsec", "prov", "sigma", "gaia_depth"]
    cols = [c for c in cols if c in d.columns]
    d[cols].to_csv(TEAM / "odd_slow_eclipsers.csv", index=False)
    print("wrote", TEAM / "odd_slow_eclipsers.csv", len(d), "rows")
    print("S1c", int(d.S1c.sum()), "S2c", int(d.S2c.sum()), "S3c", int(d.S3c.sum()),
          "S4c", int(d.S4c.sum()), "S4c_sap", int(d.S4c_sap.sum()),
          "strange", int(d.strange_corr.sum()))


if __name__ == "__main__":
    main()
