"""Check the other (secondary) eclipse phase in the downloaded TESS sectors.

For each star with a reported second phase (long_eclipses.csv), predict the
secondary times in every downloaded TESS sector.  If the phase is covered, fit
the same trapezoid used for the primary events and report whether a dip is
actually there.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd"


def main():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    sub = L[~L["tic_s"].isin(ot.WEIGHED)].copy()
    R = pd.read_csv(TEAM / "odd_tess_events.csv", dtype={"tic_s": str, "g": str})
    choices = pd.read_csv(OUT / "tess_choices.csv", dtype={"tic_s": str})
    choices = choices[choices.dataURL.notna()]
    primT = R.groupby("tic_s")["T14_d"].median()
    rows = []
    for _, r in sub.iterrows():
        tic = r["tic_s"]
        ev = R[R.tic_s == tic]
        if len(ev) == 0:
            continue
        P = float(r["lap_d"])
        T0 = float(r["eclipse_btjd"])
        ph2 = float(r["second_phase"]) if pd.notna(r["second_phase"]) else np.nan
        d2 = float(r["second_depth_pct"]) / 100.0 if pd.notna(r["second_depth_pct"]) else np.nan
        L0 = float(primT.get(tic, 0.3))
        if not np.isfinite(L0) or L0 <= 0:
            L0 = 0.3
        for f in sorted((OUT / "tess").glob(f"{tic}_s*.fits")):
            sec = int(f.stem.split("_s")[1])
            try:
                t, y, _ = ot.load_lc(tic, sec)
            except Exception:
                continue
            if not np.isfinite(ph2):
                continue
            n0 = int(np.floor((t.min() - T0) / P)) - 1
            n1 = int(np.ceil((t.max() - T0) / P)) + 1
            for n in range(n0, n1 + 1):
                ts = T0 + n * P + ph2 * P
                if not (t.min() + 0.02 < ts < t.max() - 0.02):
                    continue
                # skip if the window would be mostly outside actual data (gap)
                win = np.abs(t - ts) < max(1.2 * L0, 0.1)
                if win.sum() < 20:
                    continue
                out = ot.fit_event(t, y, ts, L0, d2 if np.isfinite(d2) else 0.05)
                if out is None:
                    continue
                rows.append(dict(
                    tic_s=tic, sector=sec, n=n, t_pred=ts, phase2=ph2,
                    second_depth_asas=d2, primary_T14=L0,
                    t0_fit=out["t0_fit"], depth_fit=out["depth_fit"],
                    err_depth=out["err_depth"], T14_d=out["T14_d"], q_edge=out["q_edge"],
                    chi2red=out["chi2red"], npts=out["npts"], snr=out["depth_fit"] / max(out["err_depth"], 1e-9) if np.isfinite(out["err_depth"]) else np.nan,
                ))
                print("sec", tic, sec, n, "ph2", ph2, "pred", round(ts, 2), "dep", round(out["depth_fit"], 3),
                      "snr", round(rows[-1]["snr"], 1), "T", round(out["T14_d"], 3), flush=True)
    S = pd.DataFrame(rows)
    S.to_csv(TEAM / "odd_tess_secondary.csv", index=False)
    print("secondary fits", len(S), "stars", S.tic_s.nunique() if len(S) else 0, flush=True)


if __name__ == "__main__":
    main()
