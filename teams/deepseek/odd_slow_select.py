"""68-ds-a: build the pre-TESS candidate sample (selected under the hashed rule)."""
from __future__ import annotations

import glob
import pathlib
import re
import sys

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(TEAM / "pylibs_wronglaps"))
IDCOLS = {"source_id", "gaia_dr4", "gaia_source_id", "dr4_source_id"}
TICCOLS = {"tic", "tic_id"}
SB_TYPES = {"SB1", "SB2", "SB1ScanAngleK1", "SB2ScanAngleK1", "AstroSpectroSB1",
            "EclipsingSpectroSB1", "EclipsingSpectroSB2"}


def collect_exclusions():
    ids, tics = set(), set()
    files = sorted(TEAM.glob("*.csv"))
    files.append(TEAM.parent / "deepseek4" / "full_check.csv")
    used = []
    for f in files:
        if f.name.startswith("odd_slow"):
            continue
        try:
            cols = list(pd.read_csv(f, nrows=0).columns)
        except Exception:
            continue
        take = [c for c in cols if c.lower() in IDCOLS]
        taket = [c for c in cols if c.lower() in TICCOLS]
        if not take and not taket:
            continue
        try:
            d = pd.read_csv(f, usecols=take + taket, low_memory=False)
        except Exception:
            continue
        for c in take:
            v = pd.to_numeric(d[c], errors="coerce").dropna()
            ids.update(int(x) for x in v if int(x) > 0)
        for c in taket:
            v = pd.to_numeric(d[c], errors="coerce").dropna()
            tics.update(int(x) for x in v if int(x) > 0)
        used.append(f.name)
    return ids, tics, used


def main():
    d = pd.read_csv(TEAM / "cache" / "wrong_laps" / "slow_rows_all_g145.csv", low_memory=False)
    # slow-row rv_n_obs_secondary from the NSS parquet if it is absent here
    if "rv_n_obs_secondary" not in d.columns:
        try:
            nss = pd.read_parquet(
                TEAM / "cache" / "wrong_laps" / "nss_in_eb.parquet",
                columns=["source_id", "period", "rv_n_obs_secondary"])
            sl = nss.sort_values(["source_id", "period"]).groupby("source_id").tail(1)
            d = d.merge(sl[["source_id", "rv_n_obs_secondary"]], on="source_id", how="left")
        except Exception as exc:  # noqa: BLE001
            print("no rv_n_obs_secondary:", exc)
            d["rv_n_obs_secondary"] = np.nan
    print("universe rows", len(d), "other", int((d.row_class == "other").sum()))
    ex_ids, ex_tics, used = collect_exclusions()
    print("exclusion tables", len(used), "source ids", len(ex_ids), "tics", len(ex_tics))

    x = d[(d.row_class == "other") & d.period.between(15, 700) & (d.g_median < 13)].copy()
    print("after other + period + G", len(x))
    geo = ((x.inclination >= 60) | (x.rv_n_obs_primary >= 1) |
           (x.get("rv_n_obs_secondary", pd.Series(np.nan, index=x.index)) >= 1) |
           x.solution_type.isin(SB_TYPES))
    x = x[geo].copy()
    print("after geometry/speeds", len(x))
    x = x[~x.source_id.isin(ex_ids)].copy()
    print("after source-id exclusions", len(x))
    x.to_csv(OUT / "eligible_pre_tics.csv", index=False)
    print(x.solution_type.value_counts().to_string())
    print("G", x.g_median.describe().round(2).to_dict())
    print("P", x.period.describe().round(1).to_dict())
    print("skew", x.g_skewness.describe().round(2).to_dict())


if __name__ == "__main__":
    main()
