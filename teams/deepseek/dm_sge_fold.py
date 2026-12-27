"""62-ds-a: fold own light, measure inner ephemeris and residuals (step 2)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
SECTORS = [14, 40, 54, 80, 81]


def load_own(sec, ap="f2", mask="02048", norm=None):
    d = np.load(OUT / f"phot_s{sec:04d}.npz")
    t, f, q = d["t"], d[ap], d["q"]
    if mask == "02048":
        m = np.isin(q, [0, 2048]) & (f > 0)
    elif mask == "0":
        m = (q == 0) & (f > 0)
    else:
        m = (f > 0)
    t, f = t[m], f[m]
    if norm is None:
        norm = np.percentile(f, 85)
    return t, f / norm


def binned_phase(t, y, P, T0, nb=200):
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    out = np.full(nb, np.nan)
    for i in range(nb):
        mm = bi == i
        if mm.sum() >= 2:
            out[i] = np.median(y[mm])
    return out, ph


if __name__ == "__main__":
    P, T0 = 2.77532231, 1683.87546
    for sec in SECTORS:
        for ap in ["f1", "f2"]:
            t, y = load_own(sec, ap)
            out, ph = binned_phase(t, y, P, T0, nb=300)
            good = np.isfinite(out)
            # out-of-eclipse scatter: phases 0.2-0.3 and 0.7-0.8 away from eclipses
            m = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
            print(f"s{sec} {ap}: n={len(t)} med={np.median(y):.4f} p85={np.percentile(y,85):.4f} "
                  f"OOT median={np.median(y[m]):.4f} MAD={1.4826*np.median(np.abs(y[m]-np.median(y[m]))):.4f} "
                  f"phase-bin-min={np.nanmin(out):.3f} max={np.nanmax(out):.3f}")
    P, T0 = 2.77532231, 1683.87546
    for sec in SECTORS:
        t, y = load_own(sec, "f2")
        # phase-folded median curve all sectors
        pass
    # combined phase curve of OOT scatter
    ph = []
    for sec in SECTORS:
        t, y = load_own(sec, "f2")
        ph.append((((t - T0) / P) % 1.0, y))
    ph = np.concatenate([x[0] for x in ph]); y = np.concatenate([x[1] for x in ph])
    for lo, hi in [(0.0, 0.08), (0.08, 0.12), (0.12, 0.16), (0.16, 0.2), (0.25, 0.3),
                   (0.4, 0.44), (0.44, 0.48), (0.48, 0.52), (0.52, 0.56), (0.56, 0.6),
                   (0.6, 0.7), (0.7, 0.8)]:
        m = (ph >= lo) & (ph < hi)
        if m.sum():
            print(f"phase {lo:.2f}-{hi:.2f}: n={m.sum():5d} med={np.median(y[m]):.4f} MAD={1.4826*np.median(np.abs(y[m]-np.median(y[m]))):.4f}")
