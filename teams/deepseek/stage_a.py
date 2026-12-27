"""Coarse stage: per-sector folded minima -> refined linear period/epoch.

This does not measure final eclipse times.  It only determines a sufficiently
accurate period and primary reference epoch so that the sector-folded timing
pass does not smear the eclipses.
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
OUT = TEAM / "cache" / "coarse_times.csv"


def wrap(x):
    return (x + 0.5) % 1.0 - 0.5


def binned_median(phase, y, nphase):
    edges = np.linspace(-0.5, 0.5, nphase + 1)
    idx = np.clip(np.searchsorted(edges, phase, side="right") - 1, 0, nphase - 1)
    order = np.argsort(idx, kind="stable")
    sidx = idx[order]
    sy = y[order]
    starts = np.r_[0, np.flatnonzero(np.diff(sidx)) + 1]
    ends = np.r_[starts[1:], len(sidx)]
    out = np.full(nphase, np.nan)
    for a, b in zip(starts, ends):
        out[int(sidx[a])] = float(np.median(sy[a:b]))
    centers = (edges[:-1] + edges[1:]) / 2.0
    return centers, out


def robust_line(x, y, clip=4.0):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    use = np.isfinite(x) & np.isfinite(y)
    for _ in range(5):
        if use.sum() < 2:
            return None
        slope, intercept = np.polyfit(x[use], y[use], 1)
        resid = y - (intercept + slope * x)
        med = np.median(resid[use])
        mad = 1.4826 * np.median(np.abs(resid[use] - med))
        if not np.isfinite(mad) or mad <= 0:
            break
        new = use & (np.abs(resid - med) <= clip * mad)
        if new.sum() < 2 or np.array_equal(new, use):
            break
        use = new
    slope, intercept = np.polyfit(x[use], y[use], 1)
    resid = y - (intercept + slope * x)
    return slope, intercept, use, resid


def coarse_fit(tics=None, nphase=240):
    pilot = pd.read_csv(ROOT / "data" / "pilot.csv").set_index("tic")
    manifest = pd.read_csv(TEAM / "cache" / "manifest.csv")
    cache = TEAM / "cache" / "lc"
    rows = []
    if tics is None:
        tics = list(pilot.index.astype(int))
    for ii, tic in enumerate(tics):
        pr = pilot.loc[tic]
        P0, t0, morph = float(pr.period_d), float(pr.t0_btjd), float(pr.morph)
        half = max(0.03, 0.28 * morph)
        files = sorted((cache / str(tic)).glob("*.fits"))
        mins = []
        for path in files:
            d = fits.getdata(path, 1)
            good = (
                (d["QUALITY"] == 0) & np.isfinite(d["TIME"])
                & np.isfinite(d["PDCSAP_FLUX"]) & (d["PDCSAP_FLUX"] > 0)
            )
            t = np.asarray(d["TIME"][good], float)
            y = np.asarray(d["PDCSAP_FLUX"][good], float)
            y = y / np.median(y) - 1.0
            phase = wrap((t - t0) / P0)
            _, prof = binned_median(phase, y, nphase)
            if np.count_nonzero(np.isfinite(prof)) < nphase // 2:
                continue
            # interpolate rare empty bins before circular smoothing
            ii_bin = np.arange(nphase)
            ok = np.isfinite(prof)
            prof = np.interp(ii_bin, ii_bin[ok], prof[ok], period=nphase)
            sm = gaussian_filter1d(prof, 1.2, mode="wrap")
            k = int(np.argmin(sm))
            phase_min = (k + 0.5) / nphase - 0.5
            depth = float(np.median(sm) - sm[k])
            noise = float(1.4826 * np.median(np.abs(np.diff(prof, 2))) / np.sqrt(6))
            # Times actually in the core of the folded dip; their mean is a
            # representative epoch for the sector-level shift.
            sel = np.abs(wrap(phase - phase_min)) <= max(0.02, 0.7 * half)
            if sel.sum() < 16:
                continue
            t_rep = float(np.mean(t[sel]))
            ph_rep = float(wrap((t_rep - t0) / P0))
            t_obs = t_rep + float(wrap(phase_min - ph_rep)) * P0
            n_cycle = int(round((t_obs - t0) / P0))
            sector = int(path.name.split("-s")[1][:4])
            mins.append(
                dict(
                    tic=int(tic), sector=sector, t_obs=t_obs, n=n_cycle,
                    phase=phase_min, depth=depth,
                    snr=float(depth / noise) if noise > 0 else np.nan,
                )
            )
        if len(mins) < 3:
            rows.append(
                dict(tic=int(tic), ok=0, reason=f"only {len(mins)} coarse dip detections")
            )
            continue
        m = pd.DataFrame(mins)
        fit = robust_line(m["n"].to_numpy(), m["t_obs"].to_numpy())
        if fit is None:
            rows.append(dict(tic=int(tic), ok=0, reason="coarse line fit failed"))
            continue
        P_fit, T0_fit, used, resid = fit
        m["used"] = used
        m["resid_s"] = resid * 86400.0
        rms_s = float(np.sqrt(np.mean(m.loc[used, "resid_s"] ** 2)))
        med_snr = float(np.nanmedian(m["snr"]))
        rows.append(
            dict(
                tic=int(tic), ok=1, P0=P0, P_fit=float(P_fit),
                dP=float(P_fit - P0), T0_fit=float(T0_fit),
                n_sectors=len(m), n_used=int(used.sum()),
                rms_s=rms_s, median_depth=float(m["depth"].median()),
                median_snr=med_snr, reason="",
            )
        )
        m.to_csv(TEAM / "cache" / f"coarse_sectors_{tic}.csv", index=False)
        if ii % 10 == 0:
            print(f"[{ii+1}/{len(tics)}] {tic} "
                  f"Pfit={P_fit:.12f} dP={P_fit-P0:+.3e} rms={rms_s:.1f}s "
                  f"used={used.sum()}/{len(m)}", flush=True)
    out = pd.DataFrame(rows).sort_values("tic")
    out.to_csv(OUT, index=False)
    print(f"WROTE {OUT}: ok={int(out.ok.sum())}/{len(out)}")
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        tics = [int(x) for x in sys.argv[1:]]
        print(coarse_fit(tics).to_string(index=False))
    else:
        print(coarse_fit().to_string(index=False))
