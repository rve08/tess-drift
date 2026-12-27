"""65-ds-a: row-level and source-level lap comparison for G<14.5 (g_median = Gaia G, checked against TIC G)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
TOL = 0.01


def add_classes(ng, tol=TOL):
    ng = ng.copy()
    ng["q"] = ng["period"] / ng["p_eb"]
    ng["is_same"] = (ng["q"] - 1).abs() <= tol
    mul = np.zeros(len(ng), dtype=bool)
    mult_target = np.ones(len(ng))
    for k in range(2, 11):
        for target in (float(k), 1.0 / k):
            ok = ((ng["q"] / target - 1).abs() <= tol).to_numpy()
            mul |= ok
            mult_target = np.where(ok & (mult_target == 1), target, mult_target)
    ng["is_mul"] = mul
    ng["mult_target"] = mult_target
    ng["row_class"] = np.where(ng["is_same"], "same", np.where(ng["is_mul"], "simple_multiple", "other"))
    return ng


def main():
    eb = pd.read_parquet(OUT / "eb_all.parquet")
    eb = eb[eb.g_median < 14.5].copy()
    eb["p_eb"] = 1.0 / eb["frequency"]
    n = pd.read_parquet(OUT / "nss_in_eb.parquet")
    ng = n[n.source_id.isin(eb.source_id)].copy().merge(
        eb[["source_id", "p_eb", "frequency", "frequency_error", "g_median", "g_num_obs"]],
        on="source_id", how="left")
    ng = add_classes(ng, TOL)

    g = ng.groupby("source_id")
    cls = pd.Series("other", index=g.size().index)
    cls[g["is_mul"].any()] = "simple_multiple"
    cls[g["is_same"].any()] = "same"
    ng["source_class"] = cls.reindex(ng.source_id).values
    # best / matched row for same/multiple sources
    ng["prec"] = np.where(ng["is_same"], 0, np.where(ng["is_mul"], 1, 2))
    ng["match_dist"] = np.where(ng["is_same"], (ng["q"] - 1).abs(),
                                np.where(ng["is_mul"], (ng["q"] / ng["mult_target"] - 1).abs(), np.inf))
    ng = ng.sort_values(["source_id", "prec", "match_dist", "period"])
    ng["row_rank"] = ng.groupby("source_id").cumcount() + 1
    # slowest row = longest period per source
    ng["is_slowest"] = ng["period"].eq(ng.groupby("source_id")["period"].transform("max"))

    ng.to_parquet(OUT / "join_rows_g145.parquet", index=False)

    print("G<14.5 EB sources:", len(eb), " with NSS row:", ng.source_id.nunique())
    print("\nROW class counts (all NSS rows of these sources):")
    print(ng["row_class"].value_counts().to_string())
    print("\nROW class x solution_type:")
    print(pd.crosstab(ng["solution_type"], ng["row_class"]).to_string())
    print("\nSOURCE class counts:")
    print(cls.value_counts().to_string())
    print("\nSOURCE class x NSS solution types (rows):")
    print(pd.crosstab(ng["solution_type"], ng["source_class"]).to_string())
    print("\nrows per source:", ng.groupby("source_id").size().value_counts().sort_index().to_dict())
    print("\nsource class for multi-row sources:")
    print(pd.crosstab(ng.groupby("source_id").size() > 1, ng.groupby("source_id")["source_class"].first()).to_string())

    # Robustness at other tolerances
    for tol in (0.003, 0.02):
        x = add_classes(ng, tol)
        print(f"\ntol {tol}: row", x["row_class"].value_counts().to_dict())
        gg = x.groupby("source_id")
        c = pd.Series("other", index=gg.size().index)
        c[gg["is_mul"].any()] = "simple_multiple"
        c[gg["is_same"].any()] = "same"
        print("  source", c.value_counts().to_dict())

    # slow-eclipse 83 check: they should be row-level other with is_slowest
    s = pd.read_csv(TEAM / "slow_sample83.csv")
    ss = ng[ng.source_id.isin(s.gaia_dr4)]
    print("\n83 slow eclipsers: rows", len(ss), "sources", ss.source_id.nunique(),
          "row class", ss["row_class"].value_counts().to_dict(),
          "source class", ss["source_class"].value_counts().to_dict(),
          "is_slowest", int(ss["is_slowest"].sum()))


if __name__ == "__main__":
    main()
