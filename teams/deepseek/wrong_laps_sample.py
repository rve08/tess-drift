"""65-ds-a: draw the frozen random samples (before any TESS data)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"


def main():
    rs = pd.read_parquet(OUT / "join_rows_g145.parquet")
    eb = pd.read_parquet(OUT / "eb_all.parquet")
    slow = rs[rs.is_slowest].copy()
    cols = ["source_id", "period", "q", "row_class", "solution_type", "subtype", "eccentricity",
            "inclination", "significance", "gof", "phot_g_n_obs", "rv_n_obs_primary",
            "astrometric_n_obs_al", "p_eb", "frequency", "frequency_error", "g_median",
            "g_num_obs", "symmetric", "source_class", "row_rank"]
    cols = [c for c in cols if c in slow.columns]
    slow = slow[cols]
    other = slow[slow["row_class"] == "other"].sort_values("source_id").reset_index(drop=True)
    mul = slow[slow["row_class"] == "simple_multiple"].sort_values("source_id").reset_index(drop=True)

    idx = np.random.default_rng(20261226).choice(len(other), size=200, replace=False)
    a = other.iloc[np.sort(idx)].reset_index(drop=True)
    rest = other.drop(index=other.index[idx]).sort_values("source_id").reset_index(drop=True)
    idxb = np.random.default_rng(20261227).choice(len(rest), size=100, replace=False)
    b = rest.iloc[np.sort(idxb)].reset_index(drop=True)
    idxs = np.random.default_rng(20261228).choice(len(mul), size=50, replace=False)
    s = mul.iloc[np.sort(idxs)].reset_index(drop=True)

    for name, d in [("wrong_laps_sample200.csv", a), ("wrong_laps_sample100.csv", b),
                    ("wrong_laps_sample_sup50.csv", s)]:
        d.to_csv(OUT / name, index=False)
        print(name, len(d), "saved")

    # also full slow table with EB columns for later marks / lists
    slow_full = slow.merge(eb.drop(columns=[c for c in ["frequency", "frequency_error", "g_median", "g_num_obs"] if c in eb.columns]),
                           on="source_id", how="left")
    slow_full.to_csv(OUT / "slow_rows_all_g145.csv", index=False)
    print("all slow rows", len(slow_full))


if __name__ == "__main__":
    main()
