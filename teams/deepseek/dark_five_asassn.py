"""ASAS-SN g/V phase-modulation test against the fixed VIMO orbit."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from dark_five_gaia_clock import predicted_delay

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "dark_five"
DER = TEAM / "cache" / "gaia_194"


def fit_band(d, row, band, H=8, tshift=0.0):
    q = d[(d.band == band) & (d.detected.astype(str) == "1")].copy()
    for c in ["bjd", "mag", "mag_err"]:
        q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q[np.isfinite(q.bjd) & np.isfinite(q.mag) & np.isfinite(q.mag_err)
          & (q.mag_err > 0) & (q.quality == 0)]
    if len(q) < 100:
        return None
    # remove independent camera zero points (medians), keeping all phases
    for cam, g in q.groupby("camera"):
        q.loc[g.index, "mag"] -= g.mag.median()
    t = q.bjd.to_numpy(float)
    y = q.mag.to_numpy(float)
    s = np.maximum(q.mag_err.to_numpy(float), 0.005)
    w = 1 / s
    t0 = t.mean()
    P = float(row.eb_pair_d) if hasattr(row, "eb_pair_d") else float(row.eb_pair_period_d)
    phi = 2 * np.pi * float(row.eb_pair_frequency) * (t - t0)
    cols = [np.ones(len(t))]
    for k in range(1, H + 1):
        cols += [np.cos(k * phi), np.sin(k * phi)]
    x = (t - t0) / 365.25
    X = np.column_stack(cols + [x])
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    dphi = np.zeros(len(t))
    for k in range(1, H + 1):
        ck = c[1 + 2 * (k - 1)]; sk = c[2 + 2 * (k - 1)]
        dphi += k * (-ck * np.sin(k * phi) + sk * np.cos(k * phi))
    # include linear phase drift (period correction) as a nuisance
    X = np.column_stack([X, -dphi * (t - t0) / 365.25])
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    r = y - X @ c
    chi0 = float(np.sum((r / s) ** 2))
    # predicted fixed-orbit delay
    t_rv = t - (2455197.5 - 0.0)  # J2010.0 JD
    d_pred = predicted_delay(t_rv + tshift, row)
    omega_in = 2 * np.pi / (P * 86400.0)
    col = -dphi * omega_in * d_pred
    X1 = np.column_stack([X, col])
    c1 = np.linalg.lstsq(X1 * w[:, None], y * w, rcond=None)[0]
    r1 = y - X1 @ c1
    chi1 = float(np.sum((r1 / s) ** 2))
    dof1 = len(t) - X1.shape[1]
    chi2red = chi1 / max(dof1, 1)
    cov = np.linalg.pinv((X1 * w[:, None]).T @ (X1 * w[:, None])) * chi2red
    be = float(np.sqrt(max(cov[-1, -1], 0)))
    beta = float(c1[-1])
    return dict(
        source_id=row.source_id, band=band, n=len(q), H=H, chi2_base=chi0,
        chi2_clock=chi1, dchi2=chi0 - chi1, beta=beta, beta_err=be,
        beta_snr=beta / be if be > 0 else np.nan, chi2red=chi2red,
        sign_correct=bool(beta > 0),
    )


def main():
    d = pd.read_csv(DER / "gaia_194_derived.csv", dtype={"source_id": str})
    tic = pd.read_csv(DER / "dark_five_tic.csv", dtype={"source_id": str})
    orb = pd.read_csv(DER / "vimo_orbits.csv", dtype={"source_id": str})
    d = d[d.rank_new.isin([2, 4, 5, 6, 9])].merge(tic[["source_id", "tic"]], on="source_id")
    d = d.merge(orb[["source_id", "t_periastron"]], on="source_id", how="left")
    rows = []
    for _, row in d.iterrows():
        fp = CACHE / f"asassn_{int(row.tic)}.csv"
        if not fp.exists():
            continue
        q = pd.read_csv(fp, comment="#")
        for band in ("g", "V"):
            r = fit_band(q, row, band)
            if r is None:
                print(row.source_id, band, "too few"); continue
            r["rank_new"] = row.rank_new
            rows.append(r)
            print(r, flush=True)
    pd.DataFrame(rows).to_csv(CACHE / "asassn_clock_results.csv", index=False)


if __name__ == "__main__":
    main()
