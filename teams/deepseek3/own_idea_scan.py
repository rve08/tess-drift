"""Shallow outer-conjunction dips in the eight cached new-hidden ASAS-SN curves."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
M = pd.read_csv(TEAM / "new_hidden_clock_models.csv")
rows = []
for _, r in M.iterrows():
    tic = str(int(r.tic))
    a = pd.read_csv(TEAM / "cache" / "new_hidden" / f"asassn_{tic}.csv", comment="#")
    a = a[(a.quality == 0) & (a.detected == 1)].copy()
    a["m"] = a.mag - a.groupby(["band", "camera"]).mag.transform("median")
    a["t"] = a.bjd - 2457000.0
    P = float(r.P_out)
    for label, tc in [("front_maxdelay", float(r.t_maxdelay_near)), ("back_mindelay", float(r.t_mindelay_near))]:
        ph = (((a.t - tc) / P + 0.5) % 1.0) - 0.5
        y = a.m.to_numpy()
        for w in [0.003, 0.007, 0.015]:
            def dep(shift):
                p = ((ph - shift + 0.5) % 1.0) - 0.5
                sel = abs(p) < w
                return float(np.median(y[sel]) - np.median(y[~sel])), int(sel.sum())
            d, n = dep(0.0)
            controls = np.array([dep(s)[0] for s in np.linspace(.05, .95, 100)])
            good = np.isfinite(controls)
            rank = float(np.mean(controls[good] >= d)) if good.sum() else float("nan")
            rows.append(dict(tic=tic, conjunction=label, width=w, n=n, depth=d,
                             control_rank_ge=rank, controls_std=float(controls.std()),
                             n_controls=int(good.sum())))
csv = pd.DataFrame(rows)
csv.to_csv(TEAM / "own_idea_scan.csv", index=False)
print("total tests", len(csv))
valid = csv[(csv.n >= 10) & np.isfinite(csv.control_rank_ge)]
print(valid.sort_values("depth", ascending=False).head(15).to_string(index=False))
print("valid tests", len(valid), "max depth", valid.depth.max(), "min rank at depth>.02",
      valid[valid.depth > .02].control_rank_ge.min() if (valid.depth > .02).any() else None)
