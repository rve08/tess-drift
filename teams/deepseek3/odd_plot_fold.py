"""Plot phase-folded TESS profiles (all event sectors aligned on primary centres) for selected stars."""
from __future__ import annotations

import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
R = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})


def fold(tic):
    ev = R[R.tic_s == tic]
    P = float(T.loc[T.tic == tic, "lap_d"].iloc[0])
    ph, yy = [], []
    for sec in ev.sector.astype(int).unique():
        t, y, _ = ot.load_lc(tic, sec)
        c0 = float(ev[ev.sector == sec].t0_fit.iloc[0])
        ph.append(((t - c0) / P) % 1.0)
        yy.append(y / np.nanmedian(y))
    return np.concatenate(ph), np.concatenate(yy), P


tics = sys.argv[1:]
fig, axes = plt.subplots(len(tics), 1, figsize=(11, 2.4 * len(tics)), squeeze=False)
for ax, tic in zip(axes.ravel(), tics):
    ph, y, P = fold(tic)
    k = np.floor(ph * 300).astype(int)
    g = pd.Series(y).groupby(k).median()
    ax.plot((g.index + 0.5) / 300, g.values, ".-", ms=2, lw=0.8)
    ax.set_title(f"{tic} P={P:.2f} d, phase-folded TESS")
    ax.set_xlabel("phase from observed primary")
fig.tight_layout()
out = TEAM / "cache" / "odd" / "fold_candidates.png"
fig.savefig(out, dpi=110)
print(out)
