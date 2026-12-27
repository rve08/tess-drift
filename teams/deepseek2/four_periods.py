"""Refine the two pair periods of each four-lap star from corrected QLP light curves."""
from __future__ import annotations

import json
import pathlib

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

import four_data as fd

TEAM = pathlib.Path(__file__).resolve().parent
PAIRS = {
    "470026602": (1.772187, 1.4225802),
    "306768262": (2.611144, 1.7289645),
    "11479549": (2.75347, 2.8234774),
    "195335089": (1.134705, 0.678956),
}


def pdm_stat(T, Y, P, nbin=100):
    idx = np.minimum(((T / P) % 1 * nbin).astype(int), nbin - 1)
    cnt = np.bincount(idx, minlength=nbin)
    mean = np.bincount(idx, Y, nbin) / np.maximum(cnt, 1)
    return np.sum((Y - mean[idx]) ** 2)


def refine(T, Y, P0, half=0.0015, n=2001, nbin=100, mask=None):
    Tt, Yy = (T, Y) if mask is None else (T[mask], Y[mask])
    Ps = np.linspace(P0 - half, P0 + half, n)
    vals = np.array([pdm_stat(Tt, Yy, P, nbin=nbin) for P in Ps])
    return Ps[np.argmin(vals)]


def centers(T, Y, P, nbin=200, prom=0.001, take=2):
    ph = (T / P) % 1
    idx = np.minimum((ph * nbin).astype(int), nbin - 1)
    prof = np.array([np.median(Y[idx == k]) if (idx == k).sum() > 2 else np.nan
                     for k in range(nbin)])
    sm = median_filter(prof, size=3, mode="wrap")
    pk, props = find_peaks(-sm, prominence=prom)
    cand = sorted([(props["prominences"][i], (pk[i] + 0.5) / nbin, sm[pk[i]])
                   for i in range(len(pk))], reverse=True)
    # choose the deepest two separated by >0.2 phase
    chosen = []
    for pr, phk, val in cand:
        if all(min(abs(phk - c[0]), 1 - abs(phk - c[0])) > 0.2 for c in chosen):
            chosen.append((phk, val, pr))
        if len(chosen) == take:
            break
    return chosen


if __name__ == "__main__":
    out = {}
    for tic, (PA0, PB0) in PAIRS.items():
        z = fd.load(tic)
        T = np.concatenate([q["t"] for q in z])
        Y = np.concatenate([q["y"] for q in z])
        print("\n=== TIC", tic, "n", len(T))
        PA = refine(T, Y, PA0, half=0.0015, n=1501, nbin=100)
        ca = centers(T, Y, PA, nbin=200, prom=0.001, take=2)
        print(" pair A P0 %.7f -> %.7f centers %s" % (PA0, PA, ca))
        # mask A eclipse windows (0.07 phase each side)
        phA = (T / PA) % 1
        keep = np.ones(len(T), dtype=bool)
        for c, *_ in ca:
            d = np.abs(((phA - c + 0.5) % 1) - 0.5)
            keep &= d > 0.08
        PB = refine(T, Y, PB0, half=0.002, n=2001, nbin=100, mask=keep)
        cb = centers(T[keep], Y[keep], PB, nbin=200, prom=0.0008, take=2)
        print(" pair B P0 %.7f -> %.7f centers %s ; masked n %d" % (PB0, PB, cb, keep.sum()))
        out[tic] = dict(PA=float(PA), PB=float(PB),
                        centersA=[(float(c[0]), float(c[1])) for c in ca],
                        centersB=[(float(c[0]), float(c[1])) for c in cb])
    (TEAM / "four_periods.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
