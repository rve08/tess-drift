"""76-ds-a: the E = 1.5 N excess in the 741-star Gaia table (Gaia-only)."""
from __future__ import annotations

import math
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
PAPER = TEAM.parent / "claude" / "paper_gaia_periods"


def main():
    d = pd.read_csv(PAPER / "gaia_short_orbits_741.csv")
    r = (d.eclipse_period_d / d.orbit_period_d).to_numpy()
    near = np.abs(r / 1.5 - 1) < 0.002
    print("741 stars; |E/(1.5N)-1|<0.002:", int(near.sum()))
    # 10 windows of width 0.006 in E/N, centred at 1.405,1.425,...,1.595 (spacing 0.02)
    w = 0.006
    centers = 1.405 + 0.02 * np.arange(10)
    counts = np.array([((r >= c - w / 2) & (r < c + w / 2)).sum() for c in centers])
    print("centers", np.round(centers, 3).tolist())
    print("counts", counts.tolist(), "mean", counts.mean(), "median", np.median(counts),
          "max", counts.max())
    # Poisson tail for the 1.5 window vs mean of the other nine
    mu = counts[counts != counts.max()].mean() if counts.max() > 0 else counts.mean()
    # use the window at 1.5 itself separately: centre 1.505 or 1.495? 1.5 is between centres.
    # instead: 10 windows with centres 1.404..1.584 step 0.02 would include 1.504 not 1.5.
    # Use the exact 1.5 window as its own window and 9 others at the same spacing.
    others = np.array([((r >= c - w / 2) & (r < c + w / 2)).sum()
                       for c in [1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.515, 1.535,
                                 1.555, 1.575, 1.595]])
    print("11 windows centred 1.385..1.595 step .02 (incl 1.5):", others.tolist())
    mu2 = float(np.mean([x for c, x in zip([1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.515,
                                             1.535, 1.555, 1.575, 1.595], others)]))
    k = int(near.sum())
    # Poisson tail P(X>=k) with mean mu2
    logp = -mu2 + k * math.log(mu2) - math.lgamma(k + 1)
    # sum tail in log space for k..k+50
    terms = [(-mu2 + j * math.log(mu2) - math.lgamma(j + 1)) for j in range(k, k + 60)]
    mx = max(terms)
    logtail = mx + math.log(sum(math.exp(t - mx) for t in terms))
    print("chance mean of other windows:", round(mu2, 2), "Poisson tail log10:", logtail / math.log(10))
    out = pd.DataFrame({"center": [1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.5, 1.515, 1.535,
                                   1.555, 1.575, 1.595],
                        "lo": [c - w / 2 for c in [1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.5,
                                                   1.515, 1.535, 1.555, 1.575, 1.595]],
                        "hi": [c + w / 2 for c in [1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.5,
                                                   1.515, 1.535, 1.555, 1.575, 1.595]],
                        "n": [int(((r >= c - w / 2) & (r < c + w / 2)).sum()) for c in
                              [1.385, 1.405, 1.425, 1.445, 1.465, 1.485, 1.5, 1.515, 1.535, 1.555,
                               1.575, 1.595]]})
    out.to_csv(TEAM / "repeat_gaia_ratio_windows.csv", index=False)
    # the 79: properties
    print(d[near].solution_type.value_counts().to_dict())
    print("near-1.5: median ecc", d[near].eccentricity.median(),
          "median N", d[near].orbit_period_d.median())
    print("not-near: median ecc", d[~near].eccentricity.median(),
          "median N", d[~near].orbit_period_d.median())


if __name__ == "__main__":
    main()
