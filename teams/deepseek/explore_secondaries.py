"""Development check of global folded minima for cached pilot targets."""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]


def wrap(x):
    return (x + 0.5) % 1.0 - 0.5


def folded_profile(files, t0, P, nb=400):
    edges = np.linspace(-0.5, 0.5, nb + 1)
    num = np.zeros(nb)
    den = np.zeros(nb)
    for f in files:
        d = fits.getdata(f, 1)
        m = (d["QUALITY"] == 0) & np.isfinite(d["TIME"]) & np.isfinite(d["PDCSAP_FLUX"]) & (d["PDCSAP_FLUX"] > 0)
        t = np.asarray(d["TIME"][m], float)
        y = np.asarray(d["PDCSAP_FLUX"][m], float)
        y = y / np.median(y) - 1.0
        ph = wrap((t - t0) / P)
        idx = np.clip(np.searchsorted(edges, ph, side="right") - 1, 0, nb - 1)
        # median via one sort/group pass per sector
        order = np.argsort(idx, kind="stable")
        sidx = idx[order]
        sy = y[order]
        starts = np.r_[0, np.flatnonzero(np.diff(sidx)) + 1]
        ends = np.r_[starts[1:], len(sidx)]
        for a, b in zip(starts, ends):
            k = int(sidx[a])
            num[k] += float(np.median(sy[a:b]))
            den[k] += 1
    return (edges[:-1] + edges[1:]) / 2, num / den


def main():
    pilot = pd.read_csv(ROOT / "data" / "pilot.csv").set_index("tic")
    manifest = pd.read_csv(TEAM / "cache" / "manifest.csv")
    counts = manifest.groupby("tic").size()
    cache = TEAM / "cache" / "lc"
    complete = []
    for tic, need in counts.items():
        d = cache / str(tic)
        if d.exists() and len(list(d.glob("*.fits"))) >= need:
            complete.append(int(tic))
    print(f"complete targets {len(complete)}")
    for tic in complete:
        row = pilot.loc[tic]
        files = sorted((cache / str(tic)).glob("*.fits"))
        ph, g = folded_profile(files, float(row.t0_btjd), float(row.period_d))
        gs = gaussian_filter1d(g, 1.5, mode="wrap")
        # Tile the periodic profile so a minimum at phase +/-0.5 is not split
        # across the array boundary.
        nt = len(gs)
        gt = np.r_[gs, gs, gs]
        peaks_t, props_t = find_peaks(-gt, distance=15, prominence=0)
        in_center = (peaks_t >= nt) & (peaks_t < 2 * nt)
        peaks = peaks_t[in_center] - nt
        props = {"prominences": props_t["prominences"][in_center]}
        # select best non-primary local minimum
        dist = np.abs(wrap(ph[peaks]))
        half0 = max(0.03, 0.28 * float(row.morph))
        keep = dist > max(half0 * 0.9, 0.04)
        cand = peaks[keep]
        prom = props["prominences"][keep] if keep.any() else np.array([])
        order = np.argsort(-prom)
        text = []
        for k in order[:3]:
            j = cand[k]
            text.append(f"q={ph[j]:+.3f} v={gs[j]:+.4f} prom={prom[k]:.4f}")
        # primary
        near = np.abs(wrap(ph)) < 0.02
        print(f"{tic} morph={float(row.morph):.3f} half={half0:.3f} "
              f"min0={gs[near].min():+.4f} " + " | ".join(text))


if __name__ == "__main__":
    main()
