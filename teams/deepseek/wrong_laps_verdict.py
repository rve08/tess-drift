"""65-ds-a: final TESS verdicts under addendum 2."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
EBCOLS = ["source_id", "derived_primary_ecl_depth", "derived_primary_ecl_depth_error",
          "derived_secondary_ecl_depth", "derived_primary_ecl_duration",
          "derived_secondary_ecl_phase", "model_type", "sample_classification", "g_skewness",
          "g_signal_to_noise", "reduced_chi2", "classification_score", "global_ranking",
          "num_model_parameters", "g_num_obs", "g_median", "frequency_error", "frequency",
          "geom_model_cosine_half_period_amplitude", "frequency_rv_consistency_flag"]


def small_rational(q, maxn=12, tol=0.005):
    """Return (p,den,err) if q is within tol of p/den with p,den <= maxn, else None."""
    best = None
    for den in range(1, maxn + 1):
        num = round(q * den)
        if num < 1 or num > maxn:
            continue
        err = abs(q - num / den) / (num / den)
        if err <= tol and (best is None or err < best[2]):
            best = (int(num), int(den), float(err))
    return best


def verdict_for(r):
    if not r["has_lc"]:
        return "no_light"
    gd = r["derived_primary_ecl_depth"]
    if not np.isfinite(gd) or gd <= 0:
        return "cannot_tell"
    rf = r["f_depth"] / gd
    rs = r["s_depth"] / gd
    fast = (r["f_z"] >= 20) and (rf >= 0.20) and (r["f_ncyc"] >= 3)
    slow = (r["s_z"] >= 20) and (rs >= 0.20) and (r["s_ncyc"] >= 3)
    zexp_f = gd * np.sqrt(max(r["f_nwin"], 1)) / r["sigma"] if r["sigma"] > 0 else 0
    zexp_s = gd * np.sqrt(max(r["s_nwin"], 1)) / r["sigma"] if r["sigma"] > 0 else 0
    sens_f = zexp_f >= 10
    sens_s = zexp_s >= 10
    if fast and slow:
        q = r["P_slow"] / r["P_eb"]
        if small_rational(q) is not None:
            return "harmonic_both"
        return "both"
    if fast:
        return "fast_only"
    if slow:
        return "slow_only"
    if sens_f and sens_s:
        return "neither_seen"
    return "cannot_tell"


def main():
    st = pd.read_csv(OUT / "stage2.csv")
    eb = pd.read_parquet(OUT / "eb_all.parquet")
    eb = eb[[c for c in EBCOLS if c in eb.columns]]
    df = st.merge(eb, on="source_id", how="left")
    df["rf"] = df["f_depth"] / df["derived_primary_ecl_depth"]
    df["rs"] = df["s_depth"] / df["derived_primary_ecl_depth"]
    df["q"] = df["P_slow"] / df["P_eb"]
    df["zexp_f"] = df["derived_primary_ecl_depth"] * np.sqrt(df["f_nwin"].clip(lower=1)) / df["sigma"]
    df["zexp_s"] = df["derived_primary_ecl_depth"] * np.sqrt(df["s_nwin"].clip(lower=1)) / df["sigma"]
    df["verdict"] = df.apply(verdict_for, axis=1)
    df["false_lap"] = df["verdict"].isin(["slow_only", "harmonic_both"])
    df.to_csv(OUT / "verdicts_all.csv", index=False)

    for g in ["A", "B", "S"]:
        x = df[df.group == g]
        print("==", g, len(x))
        print(x.verdict.value_counts().to_string())
        print(x[x["verdict"].isin(["slow_only", "harmonic_both", "both"])][
            ["source_id", "tic", "P_eb", "P_slow", "q", "rf", "rs", "f_ncyc", "s_ncyc",
             "verdict"]].round(3).to_string())


if __name__ == "__main__":
    main()
