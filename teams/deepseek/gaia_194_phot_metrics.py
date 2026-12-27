"""Epoch-photometry variability metrics for all 194 VIMO stars.

Reads whatever raw EPOCH_PHOTOMETRY files exist, computes out-of-eclipse
scatter and a phase-locked Fourier residual at the Gaia pair period, and
writes cache/gaia_194/phot_metrics.csv.  Safe to rerun while downloads
continue; the last run after all files exist is the reported one.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"


def circdist(x: np.ndarray, center: float) -> np.ndarray:
    d = (x - center + 0.5) % 1.0 - 0.5
    return np.abs(d)


def robust_sd(x: np.ndarray) -> float:
    if len(x) == 0:
        return np.nan
    med = np.median(x)
    return float(1.4826 * np.median(np.abs(x - med)))


def one(row: pd.Series) -> dict:
    sid = str(row.source_id)
    out = {
        "source_id": sid, "n_phot": 0, "n_out": 0, "phase_bins_20": 0,
        "phase_max_gap": np.nan, "out_rms_mag": np.nan, "out_p16_84_mag": np.nan,
        "out_med_err_mag": np.nan, "out_rms_over_err": np.nan,
        "out_chi2red_const": np.nan, "fourier_H": 0, "fit_rms_mag": np.nan,
        "fit_rms_over_err": np.nan, "out_fourier_rms_mag": np.nan,
        "out_fourier_over_err": np.nan, "phot_files_missing": True,
    }
    fp = ROOT / "phot" / "raw" / f"{sid}.csv"
    if not fp.exists():
        return out
    try:
        p = pd.read_csv(fp)
    except Exception:
        return out
    need = {"g_obs_time", "g_flux", "g_flux_error", "g_mag"}
    if not need.issubset(p.columns):
        return out
    for c in need:
        p[c] = pd.to_numeric(p[c], errors="coerce")
    ok = (
        np.isfinite(p.g_obs_time)
        & np.isfinite(p.g_flux)
        & np.isfinite(p.g_flux_error)
        & (p.g_flux > 0)
        & (p.g_flux_error > 0)
        & np.isfinite(p.g_mag)
    )
    p = p[ok].copy()
    if len(p) == 0:
        return out
    freq = float(row.eb_pair_frequency)
    phi = ((p.g_obs_time.to_numpy(float) - float(row.eb_reference_time)) * freq) % 1.0
    t = p.g_obs_time.to_numpy(float)
    mag = p.g_mag.to_numpy(float)
    err_mag = 1.085736 * p.g_flux_error.to_numpy(float) / p.g_flux.to_numpy(float)
    w = 1.0 / err_mag**2
    out.update(n_phot=len(p))

    # 20 phase bins, including gaps.
    hist, _ = np.histogram(phi, bins=np.linspace(0, 1, 21))
    out["phase_bins_20"] = int((hist > 0).sum())
    if (hist > 0).any():
        # longest cyclic gap between occupied bins, in phase units
        occ = np.where(hist > 0)[0]
        gaps = np.diff(np.r_[occ, occ[0] + 20])
        out["phase_max_gap"] = float(gaps.max() / 20.0)

    # Out-of-eclipse mask, with a small extra margin beyond the tabulated
    # geometric durations.
    dist = circdist(phi, float(row.eb_primary_phase))
    mask_out = dist > 0.5 * float(row.eb_primary_duration) + 0.02
    if np.isfinite(row.eb_secondary_phase) and np.isfinite(row.eb_secondary_duration):
        dist2 = circdist(phi, float(row.eb_secondary_phase))
        mask_out &= dist2 > 0.5 * float(row.eb_secondary_duration) + 0.02
    mo = mask_out & np.isfinite(mag)
    out["n_out"] = int(mo.sum())
    if mo.sum() >= 3:
        m = mag[mo]
        e = err_mag[mo]
        ww = 1.0 / e**2
        mean = float(np.sum(ww * m) / np.sum(ww))
        out["out_rms_mag"] = robust_sd(m)
        out["out_p16_84_mag"] = float((np.percentile(m, 84) - np.percentile(m, 16)) / 2)
        out["out_med_err_mag"] = float(np.median(e))
        out["out_rms_over_err"] = float(out["out_rms_mag"] / out["out_med_err_mag"]) if out["out_med_err_mag"] > 0 else np.nan
        out["out_chi2red_const"] = float(np.sum(((m - mean) / e) ** 2) / max(len(m) - 1, 1))

    # Periodic Fourier fit at the known eclipsing-pair period.  H=2..8 by BIC.
    x = t - t.mean()
    n = len(t)
    best = None
    for H in range(2, 9):
        if 2 * H + 1 >= n - 8:
            continue
        cols = [np.ones(n)]
        for k in range(1, H + 1):
            cols += [np.cos(2 * np.pi * k * freq * x), np.sin(2 * np.pi * k * freq * x)]
        X = np.column_stack(cols)
        coef, *_ = np.linalg.lstsq(X * np.sqrt(w)[:, None], mag * np.sqrt(w), rcond=None)
        r = mag - X @ coef
        chi2 = float(np.sum((r / err_mag) ** 2))
        bic = chi2 + X.shape[1] * np.log(n)
        if best is None or bic < best[0]:
            best = (bic, H, coef, r, X)
    if best is not None:
        _, H, coef, resid, X = best
        out["fourier_H"] = H
        out["fit_rms_mag"] = robust_sd(resid)
        out["fit_rms_over_err"] = float(out["fit_rms_mag"] / np.median(err_mag))
        if mo.sum() >= 3:
            out["out_fourier_rms_mag"] = robust_sd(resid[mo])
            out["out_fourier_over_err"] = float(out["out_fourier_rms_mag"] / np.median(err_mag[mo]))
    out["phot_files_missing"] = False
    return out


def main() -> None:
    d = pd.read_csv(ROOT / "gaia_194_derived.csv", dtype={"source_id": str})
    rows = [one(row) for _, row in d.iterrows()]
    m = pd.DataFrame(rows)
    m.to_csv(ROOT / "phot_metrics.csv", index=False)
    print("with files", int((~m.phot_files_missing).sum()), "of", len(m))
    print(m[["n_phot", "n_out", "phase_bins_20", "out_rms_mag",
             "out_fourier_rms_mag", "out_rms_over_err"]].describe().to_string())
    print("\nlargest out-of-eclipse scatter with >=3 out points:")
    print(m[m.n_out >= 3].sort_values("out_rms_mag", ascending=False)[
        ["source_id", "n_phot", "n_out", "phase_bins_20", "out_rms_mag",
         "out_med_err_mag", "out_rms_over_err", "out_fourier_rms_mag"]
    ].head(15).to_string(index=False))


if __name__ == "__main__":
    main()
