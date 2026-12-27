"""Prototype: subtract a smooth per-sector Fourier baseline, then fit folded shifts."""

from __future__ import annotations

import glob
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEAM = pathlib.Path(__file__).resolve().parent


def wrap(x):
    return (x + 0.5) % 1.0 - 0.5


def load_sector(path):
    data = fits.getdata(path, 1)
    good = (
        (data["QUALITY"] == 0) & np.isfinite(data["TIME"])
        & np.isfinite(data["PDCSAP_FLUX"]) & np.isfinite(data["PDCSAP_FLUX_ERR"])
        & (data["PDCSAP_FLUX"] > 0) & (data["PDCSAP_FLUX_ERR"] > 0)
    )
    t = np.asarray(data["TIME"][good], dtype=float)
    f = np.asarray(data["PDCSAP_FLUX"][good], dtype=float)
    e = np.asarray(data["PDCSAP_FLUX_ERR"][good], dtype=float)
    med = np.median(f)
    return t, f / med - 1.0, e / med


def time_detrend(t, y, e, phase, q, half, degree=3, gap=0.5):
    """Remove smooth non-phase-locked trends using only out-of-eclipse data."""
    outside = np.ones(len(t), dtype=bool)
    outside &= np.abs(wrap(phase)) > 0.9 * half
    outside &= np.abs(wrap(phase - q)) > 0.9 * half
    cuts = np.flatnonzero(np.diff(t) > gap) + 1
    bounds = np.r_[0, cuts, len(t)]
    model = np.zeros(len(t))
    for a, b in zip(bounds[:-1], bounds[1:]):
        tt, yy, ee = t[a:b], y[a:b], e[a:b]
        oo = outside[a:b]
        if oo.sum() < degree + 5 or np.ptp(tt[oo]) < 0.5:
            level = float(np.median(yy[oo])) if oo.any() else float(np.median(yy))
            model[a:b] = level
            continue
        x = (tt - np.mean(tt[oo])) / max(np.ptp(tt[oo]), 1e-6)
        ww = 1.0 / np.maximum(ee[oo], 1e-5) ** 2
        keep = np.ones(oo.sum(), dtype=bool)
        for _ in range(3):
            X = np.vander(x[oo][keep], degree + 1)
            w = ww[keep]
            beta = np.linalg.lstsq(X * np.sqrt(w)[:, None],
                                   yy[oo][keep] * np.sqrt(w), rcond=None)[0]
            pred = np.vander(x, degree + 1) @ beta
            resid = yy[oo] - pred[oo]
            sig = 1.4826 * np.median(np.abs(resid - np.median(resid)))
            if not np.isfinite(sig) or sig <= 0:
                break
            new_keep = np.abs(resid - np.median(resid)) <= 4.0 * sig
            if new_keep.sum() < degree + 5 or np.array_equal(new_keep, keep):
                break
            keep = new_keep
        model[a:b] = pred
    return y - model


def phase_bins(t, y, e, t0, P, nphase):
    phase = wrap((t - t0) / P)
    edges = np.linspace(-0.5, 0.5, nphase + 1)
    idx = np.searchsorted(edges, phase, side="right") - 1
    idx = np.clip(idx, 0, nphase - 1)
    rows = []
    for k in range(nphase):
        m = idx == k
        n = int(m.sum())
        if n < 4:
            continue
        yy = y[m]
        med = np.median(yy)
        mad = 1.4826 * np.median(np.abs(yy - med))
        if not np.isfinite(mad) or mad <= 0:
            continue
        keep = np.abs(yy - med) <= max(5.0 * mad, 1e-8)
        if keep.sum() < 3:
            continue
        yy = yy[keep]
        scatter = float(np.std(yy, ddof=1))
        formal = float(np.median(e[m][keep]))
        scatter = max(scatter, formal, 1e-7)
        # mean of the actual phases gives a better bin coordinate than centre
        ph = float(np.mean(phase[m][keep]))
        rows.append((ph, float(np.mean(yy)), len(yy) / scatter**2, len(yy)))
    return np.asarray(rows, dtype=float)


def subtract_fourier(profile, centers, widths, order=3):
    ph, y, w, n = profile.T
    out = np.ones(len(ph), dtype=bool)
    for c, hw in zip(centers, widths):
        out &= np.abs(wrap(ph - c)) > hw
    if out.sum() < 2 * order + 4:
        raise ValueError(f"only {out.sum()} baseline bins")
    cols = [np.ones(len(ph))]
    for k in range(1, order + 1):
        cols.append(np.cos(2 * np.pi * k * ph))
        cols.append(np.sin(2 * np.pi * k * ph))
    X = np.column_stack(cols)
    beta = np.linalg.lstsq(X[out] * np.sqrt(w[out])[:, None],
                           y[out] * np.sqrt(w[out]), rcond=None)[0]
    base = X @ beta
    rms = float(np.sqrt(np.average((y[out] - base[out]) ** 2, weights=w[out])))
    return ph, y - base, w, base, rms


def build_template(profiles, center, half, search, nplot=401):
    """Median residual phase curve around an eclipse; profiles are dicts."""
    grid = np.linspace(-(half + search), half + search, nplot)
    vals = []
    for ph, y, w in profiles:
        u = wrap(ph - center)
        order = np.argsort(u)
        vals.append(np.interp(grid, u[order], y[order],
                              left=np.nan, right=np.nan))
    vals = np.asarray(vals)
    template = np.nanmedian(vals, axis=0)
    # only smooth tiny bin-to-bin noise
    finite = np.isfinite(template)
    if finite.sum() < 20:
        raise ValueError("template has too few finite points")
    # interpolate rare gaps before smoothing
    template = np.interp(grid, grid[finite], template[finite])
    template = gaussian_filter1d(template, sigma=1.0, mode="nearest")
    return grid, template


def fit_shift(profile, center, grid, template, half, search):
    ph, y, w = profile
    u = wrap(ph - center)
    fixed = np.abs(u) <= half
    u = u[fixed]
    y = y[fixed]
    w = w[fixed]
    # remove any residual tiny baseline mismatch per sector
    def chi2(delta):
        t = np.interp(u - delta, grid, template, left=np.nan, right=np.nan)
        X = np.column_stack([np.ones_like(t), t])
        XT = X.T * w
        beta = np.linalg.solve(XT @ X, XT @ y)
        r = y - X @ beta
        return float(np.sum(w * r * r))

    coarse = np.linspace(-search, search, 81)
    vals = np.array([chi2(d) for d in coarse])
    k = int(np.argmin(vals))
    best = coarse[k]
    h = (coarse[1] - coarse[0]) * 2
    res = minimize_scalar(chi2, bounds=(max(-search, best - h),
                                        min(search, best + h)),
                          method="bounded", options={"xatol": 1e-8})
    delta = float(res.x)
    chi = float(res.fun)

    # second derivative of the profiled chi-square -> formal error
    hh = max(2e-6, 0.02 * max(abs(delta), (coarse[1]-coarse[0])))
    if delta - hh < -search:
        hh = (delta + search) / 2
    if delta + hh > search:
        hh = (search - delta) / 2
    hh = max(hh, 1e-7)
    cplus, cminus = chi2(delta + hh), chi2(delta - hh)
    curvature = max((cplus + cminus - 2 * chi) / (hh * hh), 1e-20)
    err = np.sqrt(2.0 / curvature)
    ndata = int(np.count_nonzero(fixed))
    dof = max(1, ndata - 4)
    if chi / dof > 1:
        err *= np.sqrt(chi / dof)
    return delta, err, chi, ndata


def main():
    tic = int(sys.argv[1]) if len(sys.argv) > 1 else 25078924
    pilot = pd.read_csv(ROOT / "data" / "pilot.csv").set_index("tic")
    row = pilot.loc[tic]
    P, t0, morph = float(row.period_d), float(row.t0_btjd), float(row.morph)
    q = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    half = max(0.03, 0.28 * morph)
    search = min(0.04, 0.7 * half)
    nphase = int(np.clip(round(90 / half), 600, 2000))
    files = sorted(glob.glob(str(TEAM / "cache" / "lc" / str(tic) / "*.fits")))
    sectors = [int(pathlib.Path(f).name.split("-s")[1][:4]) for f in files]
    print(f"tic={tic} P={P} morph={morph} half={half} search={search} nphase={nphase} nsectors={len(files)}")
    profiles = {}
    baselines = {}
    for s, f in zip(sectors, files):
        t, y, e = load_sector(f)
        ph0 = wrap((t - t0) / P)
        y = time_detrend(t, y, e, ph0, q, half, degree=3, gap=0.5)
        prof = phase_bins(t, y, e, t0, P, nphase)
        ph, r, w, base, rms = subtract_fourier(prof, [0.0, q], [half, half], order=3)
        profiles[s] = (ph, r, w)
        baselines[s] = rms
    print("baseline rms quantiles", np.round(np.quantile(list(baselines.values()), [0,.25,.5,.75,1]),5))
    outputs = {}
    for center, label in [(0.0, "p"), (q, "s")]:
        shifts = {s: 0.0 for s in sectors}
        for it in range(3):
            aligned = []
            for s in sectors:
                ph, r, w = profiles[s]
                u = wrap(ph - center) - shifts[s]
                aligned.append((u, r, w))
            grid, template = build_template(aligned, 0.0, half, search)
            new = {}
            for s, prof in zip(sectors, aligned):
                d, err, chi, nd = fit_shift(prof, 0.0, grid, template, half, search)
                new[s] = shifts[s] + d
            changes = [new[s] - shifts[s] for s in sectors]
            shifts = new
            print(f"iter {it} {label} median abs delta from prev",
                  np.median(np.abs(changes)))
        aligned = []
        for s in sectors:
            ph, r, w = profiles[s]
            u = wrap(ph - center) - shifts[s]
            aligned.append((u, r, w))
        grid, template = build_template(aligned, 0.0, half, search)
        outputs[label] = {}
        for s, prof in zip(sectors, aligned):
            d, err, chi, nd = fit_shift(prof, 0.0, grid, template, half, search)
            outputs[label][s] = ((shifts[s] + d) * P * 86400,
                                 err * P * 86400, chi, nd)
        vals = np.array([outputs[label][s][0] for s in sectors])
        errs = np.array([outputs[label][s][1] for s in sectors])
        print(label, "shift s median", np.median(vals), "std", np.std(vals, ddof=1),
              "range", vals.min(), vals.max(), "median err", np.median(errs))
        for s in sectors:
            v, err, chi, nd = outputs[label][s]
            print(f"{label} {s:3d} {v:9.2f} +/- {err:7.2f} chi2={chi:8.1f} nd={nd}")


if __name__ == "__main__":
    main()
