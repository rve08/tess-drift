"""Job 30-ds3-a: Gaia single brightness points (EPOCH_PHOTOMETRY) vs the binary phase.

Build the TESS template aligned with our per-cycle timing solution, fold the
55 Gaia G-band points on P_in, fit a phase shift (and scale/offset), and
report the eclipse-depth/phase information.  Also BP/RP where present.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
P0 = 0.2785404606517833
T_REF = 3220.0
K = 24
TESS = TEAM / "cache" / "tightest" / "tess" / "SPOC_s0070.fits"


def fourier_design(phi, K):
    cols = [np.ones_like(phi)]
    for k in range(1, K + 1):
        cols.append(np.cos(2 * np.pi * k * phi))
        cols.append(np.sin(2 * np.pi * k * phi))
    return np.array(cols).T


def build_template():
    d = fits.open(TESS)[1].data
    q = np.asarray(d["QUALITY"], int)
    t = np.asarray(d["TIME"], float)
    y = np.asarray(d["PDCSAP_FLUX"], float)
    e = np.asarray(d["PDCSAP_FLUX_ERR"], float)
    m = (q == 0) & np.isfinite(t) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    t, y, e = t[m], y[m], e[m]
    sh = pd.read_csv(TEAM / "tightest_tess_oc.csv")
    n_all = np.floor((t - T_REF) / P0 + 0.5).astype(int)
    dt = np.zeros_like(t)
    for _, r in sh.iterrows():
        dt[n_all == int(r["cycle"])] = r["shift_s"] / 86400.0
    phi = ((t - dt - T_REF) / P0) % 1.0
    X = fourier_design(phi, K)
    w = 1 / e
    coef, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    return coef


def template(coef, phi, K=K):
    return fourier_design(np.asarray(phi) % 1.0, K) @ coef


def fit_offset(tg, flux, ferr, coef, nscan=721):
    """Fit g_flux = a + b*T_template(phase + dphi), scan dphi."""
    phi0 = ((tg - T_REF) / P0) % 1.0
    # scan offset
    best = None
    for dphi in np.linspace(-0.5, 0.5, nscan):
        T = template(coef, phi0 + dphi)
        X = np.column_stack([np.ones_like(T), T])
        w = 1 / ferr
        b, *_ = np.linalg.lstsq(X * w[:, None], flux * w, rcond=None)
        r = flux - X @ b
        chi2 = np.sum((r / ferr) ** 2)
        if best is None or chi2 < best[0]:
            best = (chi2, dphi, b)
    chi2, dphi, b = best
    # chi2 of constant
    w = 1 / ferr
    const = np.sum(flux * w * w) / np.sum(w * w)
    chi2_const = np.sum(((flux - const) / ferr) ** 2)
    return dict(dphi=float(dphi), chi2=float(chi2), chi2_const=float(chi2_const),
                dchi2=float(chi2_const - chi2), a=float(b[0]), b=float(b[1]))


def main():
    coef = build_template()
    d = pd.read_csv(TEAM / "cache" / "tightest" / "gaia" / "PHOTOMETRY.csv")
    d = d[d["g_flux"].notna() & (d["g_flux_error"] > 0)].copy()
    d["btjd"] = d["g_obs_time"] - 1802.5
    d["phase"] = ((d["btjd"] - T_REF) / P0) % 1.0
    print("Gaia G points", len(d), "time", d.btjd.min(), d.btjd.max(), flush=True)
    print("g_mag percentiles", np.percentile(d.g_mag, [0, 5, 50, 95, 100]), flush=True)
    # flux expected from a flat template
    fitg = fit_offset(d.btjd.to_numpy(), d.g_flux.to_numpy(), d.g_flux_error.to_numpy(), coef)
    print("G-band phase fit:", fitg, flush=True)
    # correlation at zero offset
    T0 = template(coef, d.phase.to_numpy())
    cc = np.corrcoef(d.g_flux, T0)[0, 1]
    print("corr(g_flux, TESS template at zero offset):", cc, flush=True)
    # compare to a simple TESS sinusoid? print binned Gaia values at low/high template
    for lo, hi in [(0.0, 0.1), (0.2, 0.3), (0.45, 0.55), (0.7, 0.8)]:
        sel = (d.phase >= lo) & (d.phase < hi)
        print(f"phase {lo}-{hi}: n={sel.sum()} median g_mag={d.g_mag[sel].median() if sel.any() else np.nan:.4f}", flush=True)
    # Fit a phase shift in units of time (days) and magnitude
    fit_time_days = fitg["dphi"] * P0
    print("best dphi", fitg["dphi"], " -> time shift days", fit_time_days, "seconds", fit_time_days * 86400, flush=True)
    print("template flux range", template(coef, np.linspace(0, 1, 1000)).min(), template(coef, np.linspace(0, 1, 1000)).max(), flush=True)

    # BP/RP: fold and check variability amplitude/depth
    for col in ["bp_flux", "rp_flux"]:
        dd = d[d[col].notna() & (d[col + "_error"] > 0)].copy()
        if len(dd) > 5:
            print(col, "n", len(dd), "mag pct", np.percentile(dd[col.replace("_flux", "_mag")], [0, 5, 50, 95, 100]), flush=True)

    d[["btjd", "phase", "g_flux", "g_flux_error", "g_mag", "bp_mag", "rp_mag"]].to_csv(
        TEAM / "tightest_gaia_phot.csv", index=False
    )
    pd.DataFrame([fitg]).to_csv(TEAM / "tightest_gaia_phot_fit.csv", index=False)

    # save a small phase plot: Gaia G mag and TESS template
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.errorbar(d.phase, d.g_mag, yerr=2.5 / np.log(10) * d.g_flux_error / d.g_flux, fmt="o", ms=4, color="k", label="Gaia G single points")
    ph = np.linspace(0, 1, 1000)
    T = template(coef, ph)
    # scale TESS flux to Gaia mag on the fit: gmag ~ a_m + b_m*T ; use b_mag=-2.5/ln10*b/fluxscale not exact; skip y-scale, twin axis
    ax2 = ax.twinx()
    ax2.plot(ph, T, "r-", lw=1, alpha=0.7, label="TESS template (flux)")
    ax.set_xlabel("phase at P_in=0.27854046 d")
    ax.set_ylabel("Gaia G (mag)")
    ax2.set_ylabel("TESS PDCSAP flux")
    fig.tight_layout()
    fig.savefig(TEAM / "cache" / "tightest" / "gaia_phot_phase.png", dpi=110)
    print("saved", flush=True)


if __name__ == "__main__":
    main()
