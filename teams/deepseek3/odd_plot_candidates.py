"""Plot hand-check light curves for selected long-eclipse stars (all sectors)."""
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
TESS = TEAM / "cache" / "odd" / "tess"
R = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
S = pd.read_csv(TEAM / "odd_tess_secondary_quality.csv", dtype={"tic_s": str})
D = pd.read_csv(TEAM / "odd_extra_dips.csv", dtype={"tic_s": str})
L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)


def anchor(tic, sec):
    for tab, t0col, Tcol, kind in [(R, "t0_fit", "T14_d", "ev"), (S, "t0_fit", "T14_d", "sec")]:
        z = tab[(tab.tic_s == tic) & (tab.sector == sec)]
        if len(z):
            z = z.sort_values("depth_fit", ascending=False).iloc[0]
            return float(z[t0col]), float(z[Tcol]), kind
    z = D[(D.tic_s == tic) & (D.sector == sec)]
    if len(z):
        z = z.sort_values("snr", ascending=False).iloc[0]
        return float(z.tc), float(z.width) * 2, "extra"
    r = L[L.tic_s == tic].iloc[0]
    return float(r.eclipse_btjd), 0.3, "T0"


def main(tic):
    files = sorted(TESS.glob(f"{tic}_s*.fits"))
    if not files:
        print("no files")
        return
    n = len(files)
    fig, axes = plt.subplots(max(1, (n + 1) // 2), 2, figsize=(11, 2.2 * max(1, (n + 1) // 2)), squeeze=False)
    for ax, f in zip(axes.ravel(), files):
        sec = int(f.stem.split("_s")[1])
        t, y, _ = ot.load_lc(tic, sec)
        tc, T, kind = anchor(tic, sec)
        m = np.abs(t - tc) < max(2.0 * T, 0.15)
        ax.plot(t[m] - tc, y[m], ".", ms=1.5)
        ax.axvline(0, color="r", lw=0.5)
        ax.set_title(f"{tic} s{sec} {kind} T={T:.2f}")
        ax.set_xlabel("days from centre")
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    fig.tight_layout()
    out = TEAM / "cache" / "odd" / f"hand_{tic}.png"
    fig.savefig(out, dpi=110)
    print(out)


if __name__ == "__main__":
    for tic in sys.argv[1:]:
        main(tic)
