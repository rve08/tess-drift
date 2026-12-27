"""65-ds-a: load the Gaia DR4 bulk EB and NSS tables, keep the intersection, classify laps."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"

EB_COLS = [
    "source_id", "global_ranking", "reference_time", "frequency", "frequency_error",
    "geom_model_reference_level", "geom_model_gaussian1_phase", "geom_model_gaussian1_sigma",
    "geom_model_gaussian1_depth", "geom_model_gaussian2_phase", "geom_model_gaussian2_sigma",
    "geom_model_gaussian2_depth", "geom_model_cosine_half_period_amplitude", "model_type",
    "num_model_parameters", "reduced_chi2", "derived_primary_ecl_phase",
    "derived_primary_ecl_phase_error", "derived_primary_ecl_duration",
    "derived_primary_ecl_duration_error", "derived_primary_ecl_depth",
    "derived_primary_ecl_depth_error", "derived_secondary_ecl_phase",
    "derived_secondary_ecl_duration", "derived_secondary_ecl_depth", "frequency_rv_consistency_flag",
    "sample_classification", "bp_usable", "rp_usable", "g_skewness", "g_signal_to_noise",
    "g_median", "g_num_obs", "classification_score",
]

NSS_COLS = [
    "source_id", "solution_type", "original_solution_types", "subtype", "gof", "significance",
    "efficiency", "bic", "flags", "astrometric_n_obs_al", "astrometric_n_good_obs_al", "period",
    "period_error", "t_periastron", "t_periastron_error", "eccentricity", "eccentricity_error",
    "inclination", "inclination_error", "arg_periastron", "arg_periastron_error",
    "semi_major_axis", "semi_major_axis_error", "phot_g_n_obs", "phot_g_n_good_obs",
    "rv_n_obs_primary", "rv_n_good_obs_primary", "rv_n_obs_secondary", "rv_used",
    "rv_used_in_astrometry", "semi_amplitude_primary", "mass_function", "esinw", "ecosw",
    "n_significant_periods", "highest_peaks_ratio", "bootstrap_probability", "conf_spectro_period",
    "f_statistics", "astrometric_jitter", "ra", "dec", "parallax", "parallax_error",
    "center_of_mass_velocity", "mass_ratio", "temperature_primary", "temperature_ratio",
    "fill_factor_primary", "fill_factor_secondary", "g_luminosity_ratio",
    "eclipse_time_primary", "eclipse_time_secondary", "eclipse_duration_primary",
    "eclipse_duration_secondary", "g_rank", "bp_rank", "rp_rank", "largest_gap_in_phase",
    "n_edge_observations", "n_sucessive_empty_bins", "tuwe_uncertainty_rescaled", "tuwe",
]


def load_eb():
    d = OUT / "eb_parquet"
    files = sorted(d.glob("*.parquet"))
    parts = []
    for i, f in enumerate(files):
        t = pq.read_table(f, columns=EB_COLS)
        parts.append(t.to_pandas())
        if i % 300 == 0:
            print("eb", i, "/", len(files), flush=True)
    df = pd.concat(parts, ignore_index=True)
    df.to_parquet(OUT / "eb_all.parquet", index=False)
    print("eb rows", len(df), "unique", df.source_id.nunique(), flush=True)
    return df


def load_nss(eb_ids: np.ndarray):
    d = OUT / "nss_parquet"
    files = sorted(d.glob("*.parquet"))
    ids = np.asarray(eb_ids, dtype=np.int64)
    parts = []
    nread = 0
    for i, f in enumerate(files):
        t = pq.read_table(f, columns=NSS_COLS)
        sid = t.column("source_id").to_numpy()
        m = np.isin(sid, ids)
        nread += t.num_rows
        if m.any():
            parts.append(t.filter(m).to_pandas())
        if i % 300 == 0:
            print("nss", i, "/", len(files), "rows", nread, "kept", sum(len(p) for p in parts), flush=True)
    df = pd.concat(parts, ignore_index=True)
    df.to_parquet(OUT / "nss_in_eb.parquet", index=False)
    print("nss rows read", nread, "kept", len(df), "sources", df.source_id.nunique(), flush=True)
    return df


def classify(eb: pd.DataFrame, nss: pd.DataFrame):
    eb = eb.copy()
    eb["p_eb"] = 1.0 / eb["frequency"]
    j = nss.merge(eb[["source_id", "p_eb", "frequency", "frequency_error"]], on="source_id", how="left")
    j["q"] = j["period"] / j["p_eb"]
    j["is_same"] = (j["q"] - 1).abs() <= 0.01
    # simple multiple k = 2..10 or 1/k
    best_k = np.ones(len(j))
    is_mul = np.zeros(len(j), dtype=bool)
    for k in range(2, 11):
        for target in (float(k), 1.0 / k):
            ok = (j["q"] / target - 1).abs() <= 0.01
            is_mul |= ok.to_numpy()
            best_k = np.where(ok.to_numpy() & (best_k == 1), target, best_k)
    j["is_mul"] = is_mul
    j["mult_target"] = best_k
    # source-level precedence same > multiple > other
    g = j.groupby("source_id")
    any_same = g["is_same"].any()
    any_mul = g["is_mul"].any()
    cls = pd.Series("other", index=any_same.index)
    cls[any_mul] = "simple_multiple"
    cls[any_same] = "same"
    # matched row: same rows first (closest to 1), else multiple rows (closest relative to target)
    j["match_dist"] = np.where(j["is_same"], (j["q"] - 1).abs(),
                              np.where(j["is_mul"], (j["q"] / j["mult_target"] - 1).abs(), np.inf))
    j["prec"] = np.where(j["is_same"], 0, np.where(j["is_mul"], 1, 2))
    jj = j.sort_values(["source_id", "prec", "match_dist", "period"])
    first = jj.groupby("source_id").head(1).set_index("source_id")
    # slow row = longest period NSS row per source
    slow = j.sort_values(["source_id", "period"]).groupby("source_id").tail(1).set_index("source_id")
    res = pd.DataFrame(index=any_same.index)
    res["class"] = cls
    res["n_nss"] = g.size()
    res["n_nss_periods"] = g["period"].nunique()
    res["P_eb"] = first["p_eb"]
    for col in ["period", "solution_type", "subtype", "q", "significance", "gof", "inclination",
                "eccentricity", "phot_g_n_obs", "rv_n_obs_primary", "astrometric_n_obs_al",
                "bic", "flags", "semi_major_axis"]:
        res["match_" + col] = first[col]
        res["slow_" + col] = slow[col]
    res["max_period"] = slow["period"]
    res["min_period"] = g["period"].min()
    # also a "closest to integer harmonic" value for 'other'
    res["q_closest_slow"] = slow["q"]
    return res.reset_index()


if __name__ == "__main__":
    if not (OUT / "eb_all.parquet").exists():
        eb = load_eb()
    else:
        eb = pd.read_parquet(OUT / "eb_all.parquet")
    if not (OUT / "nss_in_eb.parquet").exists():
        nss = load_nss(eb.source_id.unique())
    else:
        nss = pd.read_parquet(OUT / "nss_in_eb.parquet")
    res = classify(eb, nss)
    res.to_csv(OUT / "join_classes.csv", index=False)
    print(res["class"].value_counts(), flush=True)
