"""62-ds-b: fit the slow lap from each star's TESS dip times, starting from Gaia's lap."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
s = pd.read_csv(TEAM / "slow_sample83.csv")


def fit_one(row, nf=4000, half=0.10):
    try:
        t = np.array([float(x) for x in str(row.dip_times_btjd).split()])
    except Exception:
        return {}
    if len(t) < 2:
        return {}
    P0 = float(row.gaia_lap_d)
    if not np.isfinite(P0) or P0 <= 0:
        return {}
    grid = P0 * (1 + np.linspace(-half, half, nf))
    # concentration with two opposite eclipse phases (4*pi phase)
    stat = np.abs(np.exp(4j * np.pi * t[:, None] / grid[None, :]).mean(axis=0))
    i = int(np.argmax(stat))
    P = float(grid[i]); Rmax = float(stat[i])
    # local quadratic peak
    if 0 < i < nf - 1:
        y0, y1, y2 = stat[i - 1], stat[i], stat[i + 1]
        den = y0 - 2 * y1 + y2
        if den < 0:
            P = float(grid[i] + 0.5 * (y0 - y2) / den * (grid[1] - grid[0]))
    # phase relative to double frequency (mod 0.5)
    ph = ((t - t[0]) / P) % 1.0
    z = np.exp(4j * np.pi * ph).mean()
    centre = (np.angle(z) / (4 * np.pi)) % 0.5
    d = ((ph - centre + 0.25) % 0.5) - 0.25
    # split into the two possible eclipse phases relative to centre: near 0 or near 0.5
    d01 = (ph - centre) % 1.0
    near0 = (np.minimum(d01, 1 - d01) < 0.12)
    near5 = (np.abs(d01 - 0.5) < 0.12)
    # two-cluster fit only if both groups have >=2
    both = bool(near0.sum() >= 2 and near5.sum() >= 2)
    if both:
        mu0 = np.mean(ph[near0]); mu5 = np.mean(ph[near5])
        dphi = (mu5 - mu0) % 1.0
    else:
        dphi = np.nan
    return dict(n_dips=len(t), P_tess=P, R2=Rmax, phase_scatter=float(np.std(d)),
                phase0=float(centre), n_near0=int(near0.sum()), n_near5=int(near5.sum()),
                both_eclipses=both, dphi=dphi)


if __name__ == "__main__":
    rows = []
    for i, row in s.iterrows():
        f = fit_one(row)
        f["tic"] = int(row.tic)
        rows.append(f)
        if (i + 1) % 20 == 0:
            pd.DataFrame(rows).to_csv(TEAM / "slow_lap_partial.csv", index=False)
            print("checkpoint", i + 1, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "slow_laps.csv", index=False)
    print(out.describe(include="all").to_string())
