"""Fold every event star's TESS data (using the observed primary centres) and
search the whole phase curve for a secondary dip.  Output odd_tess_fold_scan.csv."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
TESS = TEAM / "cache" / "odd" / "tess"
NB = 200


def main():
    T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})
    R = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
    rows = []
    for tic in T[T.tess_events > 0].tic:
        ev = R[R.tic_s == tic]
        P = float(T.loc[T.tic == tic, "lap_d"].iloc[0])
        ph_all = []
        y_all = []
        for sec in ev.sector.astype(int).unique():
            try:
                t, y, _ = ot.load_lc(tic, sec)
            except Exception:
                continue
            c0 = float(ev[ev.sector == sec].t0_fit.iloc[0])
            ph = ((t - c0) / P) % 1.0
            ph_all.append(ph)
            y_all.append(y / np.nanmedian(y))
        if not ph_all:
            continue
        ph = np.concatenate(ph_all)
        y = np.concatenate(y_all)
        k = np.floor(ph * NB).astype(int)
        k[k == NB] = NB - 1
        med = pd.Series(y).groupby(k).median()
        cnt = pd.Series(y).groupby(k).size()
        prof = np.full(NB, np.nan)
        prof[med.index.to_numpy(int)] = med.to_numpy()
        used = np.isfinite(prof)
        # primary window: exclude +-0.06 phase (12 bins)
        excl = np.zeros(NB, bool)
        for i in range(NB):
            d = min(i / NB, 1 - i / NB)
            if d < 0.06:
                excl[i] = True
        cand = (~excl) & used
        if cand.sum() < 20:
            continue
        # local baseline from bins within +-25 bins but outside +-6 of candidate
        ip = int(np.nanargmin(np.where(cand, prof, 9.0)))
        c = ip / NB
        d = np.abs(((np.arange(NB) / NB - c + 0.5) % 1.0) - 0.5)
        local = used & (d > 6.0 / NB) & (d < 30.0 / NB)
        if local.sum() < 10:
            continue
        base = np.median(prof[local])
        depth = base - prof[ip]
        sc = 1.4826 * np.median(np.abs(prof[local] - base))
        snr = depth / max(sc, 1e-5)
        rows.append(dict(tic=tic, phase=float(c), depth=float(depth), snr=float(snr),
                         base=float(base), nbin=len(med), cand_min=float(np.nanmin(prof[cand]))))
    D = pd.DataFrame(rows).sort_values("depth", ascending=False)
    D.to_csv(TEAM / "odd_tess_fold_scan.csv", index=False)
    print(D.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
