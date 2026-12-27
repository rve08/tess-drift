"""Spectral window / visit-rhythm diagnostics for TIC 376904498 (job 30-ds3-a)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "tightest" / "gaia"


def window(t, freqs):
    ph = 2 * np.pi * np.outer(freqs, t)
    return np.abs(np.mean(np.exp(1j * ph), axis=1))


def top_peaks(freqs, W, n=12):
    from scipy.signal import find_peaks

    pk, _ = find_peaks(W, prominence=0.01)
    pk = pk[np.argsort(W[pk])[::-1]][:n]
    return [(float(1 / freqs[i]), float(freqs[i]), float(W[i])) for i in pk]


def main():
    d = pd.read_csv(GAIA / "RVS_SINGLE.csv")
    d = d[d.rv_validity_flag.astype(str).str.lower() == "true"].sort_values("obs_time_rv")
    tr = (d.obs_time_rv - 1802.5).to_numpy(float)
    fr = np.linspace(1 / 1000.0, 1 / 50.0, 20000)
    Wr = window(tr, fr)
    print("RVS window: value at 1/180.29", window(tr, np.array([1 / 180.29]))[0],
          "median", np.median(Wr), "max", Wr.max(), "at P", 1 / fr[Wr.argmax()], flush=True)
    print("RVS window top peaks (P, f, W):", top_peaks(fr, Wr, 15), flush=True)
    pd.DataFrame(dict(P_d=1 / fr, W=Wr)).to_csv(TEAM / "tightest_window_rvs.csv", index=False)

    # Astrometry visit times
    import tightest_astrometry as ta

    V, _ = ta.load(GAIA / "ASTROMETRY.csv")
    tpos = np.array([v["t"] for v in V])
    Wa = window(tpos, fr)
    print("ASTRO window: value at 1/180.29", window(tpos, np.array([1 / 180.29]))[0],
          "median", np.median(Wa), "max", Wa.max(), "at P", 1 / fr[Wa.argmax()], flush=True)
    print("ASTRO window top peaks:", top_peaks(fr, Wa, 15), flush=True)
    pd.DataFrame(dict(P_d=1 / fr, W=Wa)).to_csv(TEAM / "tightest_window_astro.csv", index=False)

    # visit time pattern: distribution modulo 180 d
    ph = (tr % 180.29) / 180.29
    print("RVS visit phases mod 180.29 sorted:", np.round(np.sort(ph), 2), flush=True)

    # Gaussian-noise null: how large does the max circular-scan Delta-chi2 get
    # if the residuals were white noise with the real errors?  (diagnostic only)
    import tightest_speeds as ts

    t = tr
    sig = d.radial_velocity_error.to_numpy(float)
    A = ts.inner_basis(t) / sig[:, None]
    PA = A @ np.linalg.pinv(A)
    rng = np.random.default_rng(12345)
    y_null_max = []
    nfit = 300
    # residualised outer design from tightest_speeds.scan_circular pseudo-call
    yw = np.zeros_like(t)
    # can reuse scan_circular's internals only with y; do quick batched calc using same precomp
    freqs = np.linspace(1 / 1000.0, 1 / 50.0, 2000)
    ytmp = d.radial_velocity.to_numpy(float)
    dchi2, PA, yres, pre = ts.scan_circular(t, ytmp, sig, freqs)
    Bcp, Bsp, Scc, Sss, Scs, det = pre
    for k in range(nfit):
        noise = rng.normal(0, 1, len(t)) * sig
        yn = noise / sig
        ynres = yn - PA @ yn
        zc = Bcp @ ynres
        zs = Bsp @ ynres
        dd = (Sss * zc * zc + Scc * zs * zs - 2 * Scs * zc * zs) / det
        y_null_max.append(dd.max())
    y_null_max = np.array(y_null_max)
    print("Gaussian white-noise null max Delta-chi2 (n=300, 2000 freqs):",
          np.percentile(y_null_max, [50, 95, 99, 100]), flush=True)
    pd.DataFrame(dict(trial=np.arange(nfit), max_dchi2=y_null_max)).to_csv(TEAM / "tightest_gauss_null.csv", index=False)


if __name__ == "__main__":
    main()
