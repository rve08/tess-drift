"""76-ds-a: blind draws S1 (100 with N<13 d) and S2 (30 with N>=13 d) from the 741 table.

Run BEFORE any TESS query or light curve of this sample.  Rule: rule_repeat_gaia_test.md.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
PAPER = TEAM.parent / "claude" / "paper_gaia_periods"
CACHE = TEAM / "cache" / "wrong_laps"
OUT = TEAM / "repeat_gaia_sample.csv"


def main():
    d = pd.read_csv(PAPER / "gaia_short_orbits_741.csv")
    # 23 stars already examined with TESS in my earlier samples A/B/S
    old = pd.concat([
        pd.read_csv(CACHE / f, usecols=["source_id"])
        for f in ["wrong_laps_sample200.csv", "wrong_laps_sample100.csv",
                  "wrong_laps_sample_sup50.csv"]
    ]).drop_duplicates()
    used = set(int(x) for x in old.source_id)
    d["was_in_earlier_ds_sample"] = d.source_id.isin(used)
    print("741:", len(d), "earlier-ds-sample overlap:", int(d.was_in_earlier_ds_sample.sum()),
          "(N<13:", int((d.was_in_earlier_ds_sample & (d.orbit_period_d < 13)).sum()),
          ", N>=13:", int((d.was_in_earlier_ds_sample & (d.orbit_period_d >= 13)).sum()), ")")

    rem = d[~d.was_in_earlier_ds_sample]
    s1_all = np.sort(rem.loc[rem.orbit_period_d < 13, "source_id"].astype("int64").to_numpy())
    s2_all = np.sort(rem.loc[rem.orbit_period_d >= 13, "source_id"].astype("int64").to_numpy())
    print("remaining N<13:", len(s1_all), "remaining N>=13:", len(s2_all))

    rng1 = np.random.default_rng(20261227)
    s1 = rng1.permutation(s1_all)[:100]
    rng2 = np.random.default_rng(20261228)
    s2 = rng2.permutation(s2_all)[:30]

    out = pd.concat([
        d[d.source_id.isin(s1)].assign(group="S1"),
        d[d.source_id.isin(s2)].assign(group="S2"),
    ], ignore_index=True)
    # Gaia columns needed later: depth, skewness, period errors, coordinates
    eb = pd.read_parquet(CACHE / "eb_all.parquet", columns=[
        "source_id", "derived_primary_ecl_depth", "derived_primary_ecl_depth_error",
        "derived_primary_ecl_duration", "derived_secondary_ecl_depth", "g_skewness",
        "g_num_obs", "g_signal_to_noise", "reduced_chi2", "classification_score",
        "frequency", "frequency_error", "frequency_rv_consistency_flag"])
    jr = pd.read_parquet(CACHE / "join_rows_g145.parquet", columns=[
        "source_id", "ra", "dec", "period", "period_error", "is_slowest"])
    jr = jr[jr.is_slowest].drop_duplicates("source_id").drop(columns=["is_slowest", "period"])
    out = out.merge(eb, on="source_id", how="left").merge(jr, on="source_id", how="left")
    out["N"] = out.orbit_period_d
    out["E"] = out.eclipse_period_d
    out["rel_err_N"] = out.period_error / out.orbit_period_d
    out["rel_err_E"] = out.frequency_error / out.frequency
    out = out.sort_values(["group", "source_id"]).reset_index(drop=True)
    out.to_csv(OUT, index=False)
    print(out.groupby("group").size().to_dict())
    print(out.groupby("group")[["N", "E", "eccentricity"]].median().round(3).to_string())
    print("near 1.5 N in sample:", int(((out.E / (1.5 * out.N) - 1).abs() < 0.002).sum()))
    print("missing eb columns:", int(out.derived_primary_ecl_depth.isna().sum()),
          "missing coords:", int(out.ra.isna().sum()))
    print(out.groupby(["group", "gaia_only_call"]).size().to_string())


if __name__ == "__main__":
    main()
