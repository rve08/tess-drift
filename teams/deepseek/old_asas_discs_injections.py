"""Injection sensitivity for the ASAS-3 line-up test (46-ds-a-old-asas-discs).

Plants box fades of 5, 10, 30% lasting 3, 10, 30 days at the nominal branch-1
line-up dates of real ASAS-3 light curves, then reruns the frozen per-star
test + 1,000 null draws.  Recovery = same flag definition.
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd

from old_asas_discs_lib import BTJD_J2016  # noqa: F401
from old_asas_discs_test import star_test

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
ROOT = CACHE / "asas3"
RES = CACHE / "results.csv"
OUT_J = CACHE / "injections.jsonl"
OUT_S = CACHE / "injections_summary.csv"
STARS_CSV = CACHE / "injection_stars.csv"
N_STARS = 30
SEED = 20261226
DEPTHS = [0.05, 0.10, 0.30]
DURATIONS = [3.0, 10.0, 30.0]


def main():
    res = pd.read_csv(RES, low_memory=False)
    elig = res[(res.status == "tested") & (res.n_good >= 30) &
               (~res.forced_control.fillna(False).astype(bool))].copy()
    elig = elig.sort_values("source_id").reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    if len(elig) > N_STARS:
        idx = np.sort(rng.choice(len(elig), size=N_STARS, replace=False))
        chosen = elig.iloc[idx].copy()
    else:
        chosen = elig.copy()
    chosen.to_csv(STARS_CSV, index=False)
    print("chosen injection stars", len(chosen), flush=True)

    done = set()
    if OUT_J.exists():
        for line in OUT_J.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done.add((r["source_id"], r["depth_pct"], r["duration_d"]))
            except Exception:
                pass
    recs = []
    if OUT_J.exists():
        for line in OUT_J.read_text(encoding="utf-8").splitlines():
            try:
                recs.append(json.loads(line))
            except Exception:
                pass
    t0 = time.time()
    n_new = 0
    for ci, row in chosen.iterrows():
        sid = str(int(row["source_id"]))
        g = pd.read_csv(ROOT / sid / "good.csv")
        g = g[np.isfinite(g.btjd) & np.isfinite(g.MAG_0)]
        t = g.btjd.to_numpy(float)
        m0 = g.MAG_0.to_numpy(float)
        P0 = float(row.P0)
        Pe = float(row.sigma_P)
        T1 = float(row.t_conj_J2016_1)
        T2 = float(row.t_conj_J2016_2)
        ST1 = float(row.sigma_T0_1)
        ST2 = float(row.sigma_T0_2)
        phi = ((t - T1) / P0 + 0.5) % 1.0 - 0.5
        for depth_pct in DEPTHS:
            f = depth_pct
            dmag = -2.5 * np.log10(1.0 - f)
            for dur in DURATIONS:
                key = (sid, float(depth_pct), float(dur))
                if key in done:
                    continue
                mask = np.abs(phi) <= (dur / 2.0) / P0
                m = m0 + np.where(mask, dmag, 0.0)
                # unique deterministic seed
                seed = (int(sid) % 1000000007) * 97 + int(depth_pct * 1000) * 13 + int(dur)
                out = star_test(t, m, P0, Pe, T1, T2, ST1, ST2, n_null=1000,
                                seed=seed + SEED)
                rec = {"source_id": sid, "tic": row.get("tic"),
                       "depth_pct": float(depth_pct),
                       "duration_d": float(dur), "n_good": int(len(t)),
                       "P0": P0, "n_injected": int(mask.sum()),
                       "flag": bool(out.get("flag")), "strong": bool(out.get("strong")),
                       "p": out.get("p"), "p_date": out.get("p_date"),
                       "p_lap": out.get("p_lap"), "S_obs": out.get("S_obs"),
                       "depth_mag": out.get("depth_mag"),
                       "n_in": out.get("n_in"), "n_out": out.get("n_out"),
                       "n_laps_in": out.get("n_laps_in"),
                       "n_laps_positive": out.get("n_laps_positive"),
                       "best_k": out.get("best_k"), "best_l": out.get("best_l"),
                       "best_branch": out.get("best_branch"),
                       "window_days": out.get("window_days")}
                with OUT_J.open("a", encoding="utf-8") as h:
                    h.write(json.dumps(rec, default=str) + "\n")
                recs.append(rec)
                done.add(key)
                n_new += 1
                if n_new % 10 == 0:
                    print("inj new", n_new, "elapsed %.0fs" % (time.time() - t0),
                          "last", sid, depth_pct, dur, "flag", rec["flag"],
                          "p", rec["p"], flush=True)
    df = pd.DataFrame(recs)
    df.to_csv(OUT_S, index=False)
    print("total injections", len(df), "recovered", int(df.flag.sum()),
          "elapsed %.0f" % (time.time() - t0), flush=True)
    if len(df):
        print(df.groupby(["depth_pct", "duration_d"])["flag"].agg(["count", "mean"]).to_string())


if __name__ == "__main__":
    main()
