"""Own whole-orbit TESS eclipse timing for the two long-period leads."""
from __future__ import annotations

import glob
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "leads"

# starting periods: Gaia EclipsingBinary row for 238878215; own
# single-sector phase-dispersion estimate for 76748236.
STARS = {
    "238878215": dict(P=0.351277941),
    "76748236": dict(P=0.420466363),
}


def load_sectors(tic, provenance="TESS-SPOC"):
    files = []
    for f in sorted((ROOT / tic).glob("*.fits")):
        if provenance == "TESS-SPOC" and "tess-spoc" not in f.name:
            continue
        if provenance == "QLP" and "_qlp_" not in f.name:
            continue
        files.append(f)
    out = []
    for f in files:
        h = fits.open(f)
        d = h[1].data
        cols = list(d.columns.names)
        if provenance == "QLP":
            ycol = "SAP_FLUX" if "SAP_FLUX" in cols else "KSPSAP_FLUX"
        else:
            ycol = "PDCSAP_FLUX" if "PDCSAP_FLUX" in cols else "SAP_FLUX"
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d[ycol], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        if len(t) < 50:
            continue
        y = y / np.median(y)
        out.append(dict(sector=int(h[0].header["SECTOR"]), t=t, y=y,
                        cadence=float(np.median(np.diff(t)) * 86400),
                        provenance=provenance))
    return out


def build_template(sectors, P, shifts=None, nbins=400, smooth=9):
    if shifts is None:
        shifts = {}
    xs, ys = [], []
    for z in sectors:
        ph = (z["t"] / P - shifts.get(z["sector"], 0.0)) % 1.0
        xs.append(ph)
        ys.append(z["y"] - 1.0)
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    edges = np.linspace(0, 1, nbins + 1)
    idx = np.minimum(np.digitize(x, edges) - 1, nbins - 1)
    vals = np.full(nbins, np.nan)
    for k in range(nbins):
        m = idx == k
        if m.sum() >= 4:
            vals[k] = np.median(y[m])
    g = np.isfinite(vals)
    grid = 0.5 * (edges[:-1] + edges[1:])
    # periodic interpolation over gaps/edges
    xx = np.r_[grid[g] - 1, grid[g], grid[g] + 1]
    yy = np.r_[vals[g], vals[g], vals[g]]
    vals = np.interp(grid, xx, yy)
    vals = savgol_filter(vals, smooth, 3, mode="wrap")
    vals -= np.median(vals)
    return grid, vals


def fit_shift(z, P, template, broad=0.12, ngrid=241):
    t, y = z["t"], z["y"]
    g, v = template
    grid_shift = np.linspace(-broad, broad, ngrid)
    def prof(delta, mask=None):
        ph = (t / P - delta) % 1.0
        T = np.interp(ph, g, v, period=1.0)
        A = np.c_[np.ones_like(t), T]
        if mask is not None:
            A = A[mask]
            yy = y[mask]
        else:
            yy = y
        q, *_ = np.linalg.lstsq(A, yy, rcond=None)
        return q, yy - A @ q
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in grid_shift])
    d0 = grid_shift[np.argmin(chis)]
    step = grid_shift[1] - grid_shift[0]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                          options={"xatol": 1e-10})
    delta = res.x
    q, r = prof(delta)
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    keep = np.abs(r) < 4 * max(sig, 1e-6)
    if keep.sum() >= 30:
        res2 = minimize_scalar(lambda d: np.sum(prof(d, keep)[1] ** 2),
                               bounds=(delta - 0.002, delta + 0.002), method="bounded",
                               options={"xatol": 1e-11})
        delta = res2.x
        q, r = prof(delta, keep)
    else:
        keep = np.ones_like(t, dtype=bool)
    # error via linearised model (delta in cycles)
    ph = (t / P - delta) % 1.0
    T = np.interp(ph, g, v, period=1.0)
    dd = 1e-5
    dT = (np.interp((t / P - delta - dd) % 1.0, g, v, period=1.0)
          - np.interp((t / P - delta + dd) % 1.0, g, v, period=1.0)) / (2 * dd)
    B = np.c_[np.ones_like(t), T, -q[1] * dT]
    Bk, rk = B[keep], r
    dof = max(1, keep.sum() - 3)
    s2 = np.sum(rk**2) / dof
    try:
        cb = s2 * np.linalg.inv(Bk.T @ Bk)
        err = np.sqrt(cb[2, 2])
    except np.linalg.LinAlgError:
        err = np.nan
    return dict(delta=delta, err=err, amp=q[1], rms=sig, n=int(keep.sum()),
                rms_kept=float(np.std(rk)))


def measure(sectors, P, shifts):
    rows, det = [], []
    for z in sectors:
        r = fit_shift(z, P, template)
        shifts[z["sector"]] = r["delta"]
        # cycle number: nearest to the median time in the sector
        nrep = int(round(np.median(z["t"] / P - r["delta"])))
        # v_min is set below after templates exist; store shift for now
        rows.append(dict(tic=int(tic), sector=z["sector"], delta_cycles=r["delta"],
                         err_cycles=r["err"], n=r["n"], rms=r["rms_kept"],
                         cadence=z["cadence"]))
        det.append(rows[-1])
    return pd.DataFrame(rows)


if __name__ == "__main__":
    for tic in ("238878215", "76748236"):
        P = STARS[tic]["P"]
        for provenance in ("TESS-SPOC", "QLP"):
            sectors = load_sectors(tic, provenance)
            if len(sectors) == 0:
                continue
            shifts = {}
            for it in range(3):
                template = build_template(sectors, P, shifts)
                rows, _ = [], []
                for z in sectors:
                    r = fit_shift(z, P, template)
                    shifts[z["sector"]] = r["delta"]
                    nrep = int(round(np.median(z["t"] / P - r["delta"])))
                    rows.append(dict(tic=int(tic), sector=z["sector"],
                                     delta_cycles=r["delta"], err_cycles=r["err"],
                                     amp=r["amp"], rms=r["rms"], n=r["n"],
                                     cadence=z["cadence"], nrep=nrep))
            df = pd.DataFrame(rows)
            # find template minimum phase for the primary (deeper) and its antipode
            v_min_index = int(np.argmin(template[1]))
            v_min = template[0][v_min_index]
            # secondary minimum: nearest local min to v_min+0.5
            v2 = template[0][np.argmin(np.abs(((template[0] - v_min - 0.5 + 0.5) % 1) - 0.5))]
            print("\n==== TIC", tic, provenance, "sectors", [z["sector"] for z in sectors])
            print("template min phases: primary %.4f secondary %.4f; depth primary %.4f"
                  % (v_min, v2, 1 - template[1].min()))
            print(df.round(5).to_string(index=False))
            # measured times of primary and secondary using sector shifts
            df["t_primary"] = (df["nrep"] + v_min + df["delta_cycles"]) * P
            # For secondary, choose same nrep as primary then phase 0.5
            df["t_secondary"] = (df["nrep"] + v2 + df["delta_cycles"]) * P
            df["err_sec"] = np.hypot(df["err_cycles"] * P * 86400, 5.0)
            df.to_csv(TEAM / f"lead_{tic}_{provenance}_shifts.csv", index=False)
