"""Test for a secondary eclipse at phase 0.5 for every event star, using the
TESS-data primary centres themselves (independent of the ASAS-SN phase)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
TESS = TEAM / "cache" / "odd" / "tess"


def main():
    T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})
    R = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
    rows = []
    for tic in T[T.tess_events > 0].tic:
        ev = R[R.tic_s == tic]
        P = float(T.loc[T.tic == tic, "lap_d"].iloc[0])
        T14 = float(ev.T14_d.median())
        dep = float(ev.depth_fit.median())
        for f in sorted(TESS.glob(f"{tic}_s*.fits")):
            sec = int(f.stem.split("_s")[1])
            try:
                t, y, _ = ot.load_lc(tic, sec)
            except Exception:
                continue
            # local primary centres in this sector (if any), else from global event list
            centers = list(ev[ev.sector == sec].t0_fit.astype(float))
            if not centers:
                # use any event centre shifted by integer periods into this sector
                for c0 in ev.t0_fit.astype(float):
                    n = np.round((t.mean() - c0) / P)
                    centers.append(c0 + n * P)
            for c0 in centers:
                n0 = int(np.floor((t.min() - c0) / P)) - 1
                n1 = int(np.ceil((t.max() - c0) / P)) + 1
                for n in range(n0, n1 + 1):
                    ts = c0 + (n + 0.5) * P
                    if not (t.min() + 0.05 < ts < t.max() - 0.05):
                        continue
                    win = np.abs(t - ts) < max(1.2 * T14, 0.1)
                    if win.sum() < 20:
                        continue
                    out = ot.fit_event(t, y, ts, T14, max(dep, 0.01))
                    if out is None:
                        continue
                    snr = out["depth_fit"] / out["err_depth"] if np.isfinite(out["err_depth"]) and out["err_depth"] > 0 else np.nan
                    rows.append(dict(tic_s=tic, sector=sec, tc=ts, depth=out["depth_fit"],
                                     err=out["err_depth"], snr=snr, T14=out["T14_d"],
                                     chi2=out["chi2red"], primary_depth=dep))
    S = pd.DataFrame(rows)
    S.to_csv(TEAM / "odd_tess_halfphase.csv", index=False)
    if len(S):
        g = S.groupby("tic_s").agg(n=("depth", "size"), med_depth=("depth", "median"),
                                   max_depth=("depth", "max"), max_snr=("snr", "max"))
        print(g.sort_values("max_snr", ascending=False).round(3).to_string())
    print("rows", len(S), "stars", S.tic_s.nunique() if len(S) else 0)


if __name__ == "__main__":
    main()
