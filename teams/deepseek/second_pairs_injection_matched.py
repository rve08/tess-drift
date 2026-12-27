"""Full-data matched-ephemeris injection test of the final detection rule.

Plants a fake primary (depth 0.2/0.5/2.0%) and a secondary (30% of primary at
phase 0.5), duration 2 h, at random valid periods 0.5-10 d in EVERY usable
cleaned sector of the first 8 stars (20 trials per depth per star). The
phase-locked statistics are evaluated at the exact planted ephemeris using
the same Z_total, dip, sector and half tests as the final rule. This is the
maximum sensitivity of the rule if the period search picks the planted
family; it does not include look-elsewhere / strongest-family selection.
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd

import second_pairs_lib as L
import second_pairs_injection as BI

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
OUT = TEAM / "second_pairs_injection_matched.csv"
DURS = np.array([2.0 / 24.0])


def main():
    stars = BI.find_stars(8)
    print("stars", [(s, len(secs)) for s, _, secs in stars], flush=True)
    rng = np.random.default_rng(2026122601)
    rows = []
    for depth in BI.DEPTHS:
        for tic, pair_period, secs in stars:
            arr = np.load(CACHE / "residuals" / f"{tic}.npz")
            base = {}
            for sec in secs:
                tt = arr[f"s{sec}_t"].astype(float)
                yy = arr[f"s{sec}_y"].astype(float)
                base[sec] = (tt, yy, L.sigma_box(tt, yy), float(0.5 * (tt.min() + tt.max())))
            for trial in range(20):
                for _ in range(1000):
                    P = float(np.exp(rng.uniform(np.log(0.5), np.log(10.0))))
                    if BI.valid_period(P, pair_period):
                        break
                t0 = float(rng.uniform(0, P) + base[secs[0]][0].min())
                secdata = {}
                for sec in secs:
                    tt, yy0, sig, tmid = base[sec]
                    yy = yy0.copy()
                    BI.inject(yy, tt, P, t0, depth)
                    secdata[sec] = {"tt": tt, "yy": yy, "sig": sig, "t_mid": tmid}
                st = L.phase_locked_stats(P, t0, 2.0 / 24.0, secdata)
                d1, d2 = st["mean_depth_first"], st["mean_depth_second"]
                ratio = (max(d1, d2) / min(d1, d2)) if (np.isfinite(d1) and np.isfinite(d2) and d1 > 0 and d2 > 0) else np.inf
                ok = (st["Z_total"] >= 10 and st["n_dips_good"] >= 3
                      and st["n_good_sectors"] >= 2
                      and st["Z_first"] >= 4 and st["Z_second"] >= 4
                      and 0.5 <= ratio <= 2.0)
                rows.append({
                    "star": tic, "depth_pct": round(depth * 100, 3),
                    "trial": trial, "P_planted_d": P, "Z_total": st["Z_total"],
                    "n_dips_good": st["n_dips_good"],
                    "n_good_sectors": st["n_good_sectors"],
                    "Z_first": st["Z_first"], "Z_second": st["Z_second"],
                    "depth_ratio": ratio, "recovered": bool(ok),
                })
            print(tic, depth, "done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT, index=False)
    print(d.groupby("depth_pct").recovered.agg(["count", "sum", "mean"]).to_string())


if __name__ == "__main__":
    main()
