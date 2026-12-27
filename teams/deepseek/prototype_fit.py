"""Development prototype for sector-folded timing.  Not a final result file."""

from __future__ import annotations

import glob
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import minimize_scalar


ROOT = pathlib.Path(__file__).resolve().parents[2]
TEAM = pathlib.Path(__file__).resolve().parent


def wrap(x):
    return (x + 0.5) % 1.0 - 0.5


def load_sector(path):
    data = fits.getdata(path, 1)
    good = (
        (data["QUALITY"] == 0)
        & np.isfinite(data["TIME"])
        & np.isfinite(data["PDCSAP_FLUX"])
        & np.isfinite(data["PDCSAP_FLUX_ERR"])
        & (data["PDCSAP_FLUX"] > 0)
        & (data["PDCSAP_FLUX_ERR"] > 0)
    )
    t = np.asarray(data["TIME"][good], dtype=float)
    f = np.asarray(data["PDCSAP_FLUX"][good], dtype=float)
    e = np.asarray(data["PDCSAP_FLUX_ERR"][good], dtype=float)
    med = np.median(f)
    return t, f / med - 1.0, e / med


def bin_sector(t, y, e, t0, P, c, W, R, nbins_template=80, max_clip=5.0):
    """Bin one sector's folded curve around phase centre c.

    Returns mean phases, robust mean flux in each bin, and inverse-variance
    weights based on the observed within-bin scatter.
    """
    u = wrap((t - t0) / P - c)
    src = np.abs(u) <= W + R
    u, y, e = u[src], y[src], e[src]
    width = 2.0 * W / nbins_template
    edges = np.arange(-(W + R), W + R + width, width)
    idx = np.digitize(u, edges) - 1
    rows = []
    for k in range(len(edges) - 1):
        m = idx == k
        n = int(np.count_nonzero(m))
        if n < 5:
            continue
        yy = y[m]
        med = np.median(yy)
        mad = 1.4826 * np.median(np.abs(yy - med))
        if not np.isfinite(mad) or mad <= 0:
            continue
        keep = np.abs(yy - med) <= max(5.0 * mad, 1e-8)
        if np.count_nonzero(keep) < 3:
            continue
        yy = yy[keep]
        mean = float(np.mean(yy))
        scatter = float(np.std(yy, ddof=1))
        # Use the larger of observed scatter and scatter implied by the
        # catalog formal errors.  This guards against suppressed error columns.
        formal = float(np.median(e[m][keep]))
        scatter = max(scatter, formal, 1e-7)
        weight = len(yy) / scatter**2
        rows.append((float(np.mean(u[m][keep])), mean, weight, len(yy)))
    arr = np.asarray(rows, dtype=float)
    return arr  # columns u, y, w, n


def fit_shift(profile, grid, template, W, R):
    """Profile-likelihood fit of a template shift to one binned sector curve."""
    u, y, w, _ = profile.T

    fixed = np.abs(u) <= W

    def chi2(delta):
        tt = np.interp(u - delta, grid, template, left=np.nan, right=np.nan)
        m = fixed & np.isfinite(tt)
        if np.count_nonzero(m) < 8:
            return 1e30
        t = tt[m]
        yy = y[m]
        ww = w[m]
        # Weighted linear fit y = offset + scale * template at each trial shift.
        X = np.column_stack([np.ones_like(t), t])
        XT = X.T * ww
        try:
            beta = np.linalg.solve(XT @ X, XT @ yy)
        except np.linalg.LinAlgError:
            return 1e30
        r = yy - X @ beta
        return float(np.sum(ww * r * r))

    coarse = np.linspace(-R, R, 81)
    vals = np.array([chi2(d) for d in coarse])
    best = coarse[np.argmin(vals)]
    half = (coarse[1] - coarse[0]) * 2.0
    lo, hi = max(-R, best - half), min(R, best + half)
    res = minimize_scalar(chi2, bounds=(lo, hi), method="bounded",
                          options={"xatol": 1e-7})
    return float(res.x), float(res.fun)


def main():
    tic = int(sys.argv[1]) if len(sys.argv) > 1 else 25078924
    pilot = pd.read_csv(ROOT / "data" / "pilot.csv").set_index("tic")
    row = pilot.loc[tic]
    P0, t0, morph = float(row.period_d), float(row.t0_btjd), float(row.morph)
    files = sorted(glob.glob(str(TEAM / "cache" / "lc" / str(tic) / "*.fits")))
    sectors = [int(pathlib.Path(f).name.split("-s")[1][:4]) for f in files]
    W = max(0.03, 0.28 * morph)
    R = min(0.08, max(0.02, 1.2 * W))
    print(f"tic={tic} P={P0} t0={t0} morph={morph} W={W} R={R} nsectors={len(files)}")
    data = {s: load_sector(f) for s, f in zip(sectors, files)}

    for c, label in [(0.0, "p")]:
        profiles = {}
        for s in sectors:
            t, y, e = data[s]
            profiles[s] = bin_sector(t, y, e, t0, P0, c, W, R)
        grid = np.linspace(-(W + R), W + R, 321)
        vals = []
        for s in sectors:
            ub, yb, wb, nb = profiles[s].T
            vals.append(np.interp(grid, ub, yb, left=np.nan, right=np.nan))
        template = np.nanmedian(np.asarray(vals), axis=0)
        # Very light smooth to avoid bin-to-bin sampling noise driving slope.
        from scipy.ndimage import gaussian_filter1d
        template = gaussian_filter1d(template, sigma=0.8, mode="nearest")
        shifts = {}
        for s in sectors:
            d, chi = fit_shift(profiles[s], grid, template, W, R)
            shifts[s] = d
            print(f"{label} sector {s:3d} shift={d*P0*86400:9.2f} s  "
                  f"chi2={chi:8.1f} nobs={len(profiles[s])}")
        arr = np.array([shifts[s] for s in sectors]) * P0 * 86400
        print("median", np.median(arr), "std", np.std(arr, ddof=1),
              "range", arr.min(), arr.max())


if __name__ == "__main__":
    main()
