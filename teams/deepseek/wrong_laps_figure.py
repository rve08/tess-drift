"""65-ds-a: one clear figure (run with system python, which has matplotlib)."""
from __future__ import annotations

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
v = pd.read_csv(TEAM / "wrong_laps_in_gaia.csv")

fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), gridspec_kw={"width_ratios": [1.1, 1.5, 1.4]})

# (a) lap classes
ax = axes[0]
names = ["same", "simple\nmultiple", "something\nelse"]
counts = [50473, 815, 13842]
pct = [77.5, 1.25, 21.25]
cols = ["#4c78a8", "#f58518", "#e45756"]
bars = ax.bar(names, counts, color=cols)
ax.set_yscale("log")
ax.set_ylim(100, 3e5)
ax.set_ylabel("Gaia DR4 EB sources with an NSS orbit (G < 14.5)")
ax.set_title("(a) EB lap vs slowest NSS lap\n65,130 sources, one slowest NSS row each", fontsize=11)
for b, c, p in zip(bars, counts, pct):
    ax.text(b.get_x() + b.get_width() / 2, c * 1.25, f"{c:,}\n({p:.2f}%)", ha="center", va="bottom", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)

# (b) TESS verdicts sample A
ax = axes[1]
order = ["fast_only", "slow_only", "harmonic_both", "both", "neither_seen", "cannot_tell", "no_light"]
labels = ["fast pair only\n(EB lap good)", "slow lap only\n(EB lap false)", "harmonic_both\n(EB lap false)", "both\n(real triple)",
          "neither seen", "cannot tell", "no TESS light"]
vc = v[v.group == "A"].verdict.value_counts()
vals = [int(vc.get(k, 0)) for k in order]
colors = ["#4c78a8", "#e45756", "#e45756", "#72b7b2", "#9d9d9d", "#c7c7c7", "#e6e6e6"]
bars = ax.barh(range(len(order)), vals, color=colors)
ax.set_yticks(range(len(order)))
ax.set_yticklabels(labels, fontsize=9)
ax.invert_yaxis()
ax.set_xlim(0, 140)
ax.set_xlabel("stars in random sample A (n = 200)")
ax.set_title("(b) TESS verdicts, sample A (all 'something else')\nfalse EB lap = 17/200 = 8.5%  (slow_only 15 + harmonic 2)", fontsize=11)
for b, x in zip(bars, vals):
    ax.text(x + 2, b.get_y() + b.get_height() / 2, str(x), va="center", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)

# (c) Gaia-only mark: skewness
ax = axes[2]
lab = v[v.verdict.isin(["fast_only", "slow_only", "both", "harmonic_both", "neither_seen"])].copy()
lab["false"] = lab.verdict.isin(["slow_only", "harmonic_both"])
data, positions, colors2 = [], [], []
for grp in ["A", "B"]:
    x = lab[lab.group == grp]
    data += [x.loc[~x.false, "g_skewness"].dropna(), x.loc[x.false, "g_skewness"].dropna()]
    positions += [0 if grp == "A" else 2, 1 if grp == "A" else 3]
    colors2 += ["#4c78a8", "#e45756"]
bp = ax.boxplot(data, positions=positions, widths=0.6, patch_artist=True, showfliers=True,
                flierprops=dict(marker=".", markersize=3, alpha=0.4))
for patch, c in zip(bp["boxes"], colors2):
    patch.set_facecolor(c); patch.set_alpha(0.75)
for med in bp["medians"]:
    med.set_color("black")
ax.axhline(4.5, color="black", ls="--", lw=1.2)
ax.text(3.45, 4.75, "cut chosen\non A: 4.5", ha="right", fontsize=8.5)
ax.set_xticks(positions)
ax.set_xticklabels(["A\ngood", "A\nfalse", "B\ngood", "B\nfalse"], fontsize=9)
ax.set_ylabel("g_skewness (Gaia EB table)")
ax.set_title("(c) Gaia-only mark: skewness ranks well but the A cut fails on B\nA: 17/17 caught, 16/144 FP; B: 1/5 caught, 9/79 FP", fontsize=10.5)
ax.spines[["top", "right"]].set_visible(False)

fig.suptitle("65-ds-a: the Gaia DR4 eclipsing-pair table gives a wrong fast lap in 'something else' sources", fontsize=13, y=1.0)
fig.tight_layout()
fig.savefig(TEAM / "wrong_laps_in_gaia.png", dpi=170, bbox_inches="tight")
fig.savefig(TEAM / "wrong_laps_in_gaia.svg", bbox_inches="tight")
print("saved")
