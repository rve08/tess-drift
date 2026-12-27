"""Explore the ten other planet stars: fold clean sectors on the paper period."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import other_timing as ot  # noqa: E402

PAPER = {274182408: 6.554, 396170777: 6.5656, 56023695: 8.177, 61656788: 4.3028,
         252497283: 5.0403, 196989952: 7.281, 343127696: 4.672, 64366964: 4.459,
         286310830: 8.3687, 399127035: 5.448}
TICS = list(PAPER)


NB = 500


def prof(t, y, P, nb=NB):
    ph = (t / P) % 1.0
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    med = np.array([np.median(y[idx == k]) if np.sum(idx == k) >= 3 else np.nan
                    for k in range(nb)])
    return med


def dip_stats(med, nb=NB):
    k = int(np.nanargmin(med))
    ph = (k + 0.5) / nb
    depth = 1 - med[k]
    # neighbours for a parabolic centre
    km, kp = (k - 1) % nb, (k + 1) % nb
    if np.isfinite(med[km]) and np.isfinite(med[kp]):
        den = med[km] - 2 * med[k] + med[kp]
        if den > 0:
            ph = (k + 0.5 + 0.5 * (med[km] - med[kp]) / den) / nb
    # half-depth width (contiguous; skip bins without points)
    lev = 1 - 0.5 * depth
    lo = k
    for _ in range(nb):
        j = (lo - 1) % nb
        if not np.isfinite(med[j]) or med[j] > lev:
            break
        lo = j
    hi = k
    for _ in range(nb):
        j = (hi + 1) % nb
        if not np.isfinite(med[j]) or med[j] > lev:
            break
        hi = j
    hwidth = ((hi - lo) % nb + 1) / nb
    return ph % 1.0, depth, hwidth


if __name__ == "__main__":
    for tic in TICS:
        ds = dict(ot.datasets(tic))["clean"]
        P = PAPER[tic]
        print("=====", tic, "P0", P, "sectors", [(z["sector"], z["prov"]) for z in ds], flush=True)
        allv, ally = [], []
        for z in ds:
            t, y = z["t"], z["y"]
            # per-sector median normalisation already done by datasets? datasets gives raw y
            y = y / np.median(y)
            med = prof(t, y, P)
            ph1, d1, w1 = dip_stats(med)
            # second dip: exclude +-0.15 phase around first
            k = int(round(ph1 * NB - 0.5))
            nb = NB
            dd = np.abs(((np.arange(nb) - k + nb / 2) % nb) - nb / 2) / nb
            med2 = med.copy(); med2[dd < 0.15] = np.nan
            ph2, d2, w2 = dip_stats(med2)
            print(f"  s{z['sector']:<3} {z['prov']:9s} n={len(t):5d} "
                  f"p ph={ph1:.4f} dep={d1:.4f} hw={w1:.4f} | "
                  f"s ph={ph2:.4f} dep={d2:.4f} hw={w2:.4f}", flush=True)
            ph = (t / P) % 1.0
            allv.append(ph); ally.append(y - 1)
        v = np.concatenate(allv); yy = np.concatenate(ally)
        nb = NB
        idx = np.minimum((v * nb).astype(int), nb - 1)
        med = np.array([np.median(yy[idx == k]) if np.sum(idx == k) >= 3 else np.nan for k in range(nb)]) + 1
        ph1, d1, w1 = dip_stats(med)
        k = int(round(ph1 * nb - 0.5))
        dd = np.abs(((np.arange(nb) - k + nb / 2) % nb) - nb / 2) / nb
        med2 = med.copy(); med2[dd < 0.15] = np.nan
        ph2, d2, w2 = dip_stats(med2)
        print(f"  ALL ph1={ph1:.4f} d1={d1:.4f} hw1={w1:.4f} | ph2={ph2:.4f} d2={d2:.4f} hw2={w2:.4f}")
