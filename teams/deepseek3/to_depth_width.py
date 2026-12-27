"""Job 72-ds3-a: per-sector light-curve amplitude and width from own photometry."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one" / "own"
SECTORS = [8, 34, 61, 88, 99]
# Use the effective half-wave frequency including the null fit's small drift.
FREQ = 2.672222638273948
P_ORB = 1.0 / FREQ
DRIFT = 0.8935727450258703  # seconds/day, from the global Fourier fit
F_HALF = 2.0 * (FREQ + DRIFT / (P_ORB * 86400.0))  # cycles/day at 0.18711 d
T0 = 3000.0
K = 6


def design(t):
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        a = 2 * np.pi * k * F_HALF * (t - T0)
        cols += [np.cos(a), np.sin(a)]
    return np.column_stack(cols)


def dip_width_from_model(coef, n=20001):
    ph = np.linspace(0, 1, n, endpoint=False)
    y = np.full(n, coef[0])
    for k in range(1, K + 1):
        a = 2 * np.pi * k * ph
        y += coef[1 + 2 * (k - 1)] * np.cos(a) + coef[2 + 2 * (k - 1)] * np.sin(a)
    imax = int(np.argmax(y)); imin = int(np.argmin(y))
    ymax = y[imax]; ymin = y[imin]
    half = (ymax + ymin) / 2.0
    # unwrap the profile around the minimum to find the crossings at half depth
    # index coordinates relative to the minimum in (-0.5,0.5)
    idx = (np.arange(n) - imin) % n
    rel_phase = idx / n  # 0 at min, up to 1
    order = np.argsort(rel_phase)
    yy = y[order]
    rr = rel_phase[order]
    # find first crossing on each side of the min (rr goes 0..~1)
    below = yy < half
    # contiguous interval containing rr=0 in circular phase
    # start at the minimum and walk both directions until crossing threshold
    imin2 = int(imin)
    # go forward
    j = imin2
    nf = 0
    while y[j % n] < half:
        j += 1; nf += 1
        if nf > n: break
    j2 = imin2
    nb = 0
    while y[j2 % n] < half:
        j2 -= 1; nb += 1
        if nb > n: break
    width = (nf + nb) / n
    return dict(ymax=float(ymax), ymin=float(ymin), depth=float(ymax - ymin),
                fwhm_phase=float(width), dip_max_phase=float(imax / n),
                dip_min_phase=float(imin / n))


if __name__ == "__main__":
    rows = []
    profiles = []
    for sec in SECTORS:
        z = np.load(D / f"own_s{sec:04d}.npz")
        q = np.asarray(z["q"]).astype(int)
        t = np.asarray(z["t"], float); y = np.asarray(z["flux_r2.5"], float)
        good = (q == 0) & np.isfinite(t) & np.isfinite(y)
        t = t[good]; y = y[good] / np.median(y[good]) - 1.0
        X = design(t)
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ coef
        dd = dip_width_from_model(coef)
        dd.update(sector=sec, n=len(t), rms=float(np.std(resid, ddof=1)),
                  fwhm_days=float(dd["fwhm_phase"] / F_HALF))
        rows.append(dd)
        # store a profile for a figure later
        ph = np.linspace(0, 1, 500)
        Xg = [np.ones(len(ph))]
        for k in range(1, K + 1):
            a = 2 * np.pi * k * ph
            Xg += [np.cos(a), np.sin(a)]
        prof = np.column_stack(Xg) @ coef
        profiles.append((sec, ph, prof))
        print(sec, dd, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(TEAM / "tight_one_depth_width.csv", index=False)
    print(df[["sector", "depth", "fwhm_phase", "fwhm_days", "rms"]].to_string(index=False))
    # simple weighted/unweighted linear trend of depth and width with sector midpoint
    tmid = []
    for sec in SECTORS:
        z = np.load(D / f"own_s{sec:04d}.npz"); q = np.asarray(z["q"]).astype(int); t = np.asarray(z["t"], float)
        g = (q == 0) & np.isfinite(t); tmid.append(np.mean(t[g]))
    tmid = np.array(tmid)
    for name in ["depth", "fwhm_phase"]:
        vals = df[name].to_numpy()
        slope, intercept = np.polyfit(tmid - tmid.mean(), vals, 1)
        print(name, "trend per 1000d", slope * 1000, "mean", vals.mean(),
              "relative", slope * 1000 / vals.mean())
    # store profile data
    np.savez(TEAM / "tight_one_depth_width_profiles.npz",
             **{f"sec{s}_ph": ph for s, ph, prof in profiles},
             **{f"sec{s}_prof": prof for s, ph, prof in profiles},
             tmid=tmid)
