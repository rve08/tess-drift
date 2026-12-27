"""Plot full TESS sector with marked primary events and extra-dip candidates."""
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
D = pd.read_csv(TEAM / "odd_extra_dips.csv", dtype={"tic_s": str})
S = pd.read_csv(TEAM / "odd_tess_secondary_quality.csv", dtype={"tic_s": str})

jobs = [(a.split(":")[0], int(a.split(":")[1])) for a in sys.argv[1:]]
fig, axes = plt.subplots(len(jobs), 1, figsize=(14, 2.6 * len(jobs)), squeeze=False)
for ax, (tic, sec) in zip(axes.ravel(), jobs):
    t, y, _ = ot.load_lc(tic, sec)
    ax.plot(t, y, ".", ms=1, alpha=0.6)
    for _, r in R[(R.tic_s == tic) & (R.sector == sec)].iterrows():
        ax.axvline(r.t0_fit, color="r", lw=0.8, alpha=0.8)
    for _, r in D[(D.tic_s == tic) & (D.sector == sec)].iterrows():
        ax.axvline(r.tc, color="b", lw=0.8, alpha=0.5)
    for _, r in S[(S.tic_s == tic) & (S.sector == sec)].iterrows():
        ax.axvline(r.t0_fit, color="g", lw=0.8, alpha=0.5)
    ax.set_title(f"{tic} s{sec}  red=event blue=extra green=secondary")
fig.tight_layout()
out = TEAM / "cache" / "odd" / "full_suspicious.png"
fig.savefig(out, dpi=100)
print(out)
