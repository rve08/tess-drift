"""Finalize the 56-ds-a average-clock table: Gaia class, best model, rank."""
from __future__ import annotations
import numpy as np
import pandas as pd
from pathlib import Path

TEAM = Path(__file__).resolve().parent
d = pd.read_csv(TEAM / "hidden_in_the_clock.csv")
t = pd.read_csv(TEAM / "turning_orbits.csv")
gcols = ["tic", "source_id", "ra", "dec", "gmag", "turns", "turns_3x",
         "gaia_third", "outer_orbit_periods", "ruwe",
         "gaia_accel", "gaia_nonlinear", "orbit_rows", "turn_sig",
         "turn_deg_yr", "ratio_to_expected", "es", "es_cat", "e", "omega_deg"]
# Idempotent: drop columns produced by a previous run of this script.
d = d.drop(columns=[c for c in gcols + ["gaia_class", "ruwe_wobble", "best_model", "best_dbic",
                                         "best_amp_s", "best_period_d", "new_rank",
                                         "D_amp", "avg_clock_amp_s", "span_yr"]
                    if c != "tic"
                    if c in d.columns])
d = d.merge(t[gcols], on="tic", how="left")

def gclass(r):
    if not bool(r.get("tested", False)):
        return "not_tested"
    oop = r.get("outer_orbit_periods")
    if oop is not None and pd.notna(oop) and str(oop).strip() != "":
        return "gaia_third_orbit"
    if bool(r.get("gaia_accel", False)) or bool(r.get("gaia_nonlinear", False)):
        return "gaia_curved_path"
    if bool(r.get("orbit_rows", 0)):
        return "gaia_inner_orbit_only"
    return "gaia_nothing"

d["gaia_class"] = d.apply(gclass, axis=1)
d["ruwe_wobble"] = pd.to_numeric(d.get("ruwe"), errors="coerce") > 1.4

def best(r):
    out = dict(best_model="", best_dbic=np.nan, best_amp_s=np.nan, best_period_d=np.nan)
    q = r.get("dbic_q_adj", np.nan); aq = r.get("amp_q_adj", np.nan)
    s = r.get("dbic_s_adj", np.nan); as_ = r.get("amp_s_adj", np.nan)
    qok = np.isfinite(q) and aq >= 30
    sok = np.isfinite(s) and as_ >= 30
    if qok and (not sok or q >= s):
        out.update(best_model="bend", best_dbic=q, best_amp_s=aq)
    elif sok:
        out.update(best_model="wave", best_dbic=s, best_amp_s=as_,
                   best_period_d=r.get("P_s_adj", np.nan))
    return pd.Series(out)

d = pd.concat([d, d.apply(best, axis=1)], axis=1)
# explicit aliases asked for in the job ("D_amp", average-clock amplitude)
d["D_amp"] = d["D_adj"]
d["avg_clock_amp_s"] = d["best_amp_s"]
d["span_yr"] = d["span_d"] / 365.25
d = d.sort_values(["candidate", "p_perm", "D_adj"], ascending=[False, True, False],
                  na_position="last").reset_index(drop=True)
d.insert(0, "new_rank", range(1, len(d) + 1))
first = ["new_rank", "tic", "source_id", "P_d", "n_sectors", "span_d", "span_yr",
         "D_adj", "D_amp", "p_perm", "best_model", "best_dbic", "avg_clock_amp_s",
         "best_amp_s", "best_period_d", "gaia_class", "ruwe", "ruwe_wobble",
         "turns", "gap_g2_s", "candidate", "note"]
d = d[first + [c for c in d.columns if c not in first]]
d.to_csv(TEAM / "hidden_in_the_clock.csv", index=False)
d.head(10).to_csv(TEAM / "hidden_in_the_clock_top10.csv", index=False)
print("tested", int(d.tested.fillna(False).sum()), "candidates", int(d.candidate.fillna(False).sum()))
print("p<=0.01 tested:", int(((d.p_perm <= 0.01) & (d.tested == True)).sum()),
      "of", int(d.tested.sum()))
print(d.head(12)[["new_rank", "tic", "P_d", "n_sectors", "D_adj", "p_perm",
                   "best_model", "best_dbic", "best_amp_s", "best_period_d",
                   "gaia_class", "turns"]].to_string(index=False))
print(d.gaia_class.value_counts().to_string())
