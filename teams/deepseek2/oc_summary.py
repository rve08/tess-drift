"""Summary tests of the TESS O-C vs the Gaia photocentre light path."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
df = pd.read_csv(TEAM / "tess_oc_with_pred.csv")


def fit(y, sig, cols):
    A = np.array(cols).T
    q, *_ = np.linalg.lstsq(A / sig[:, None], y / sig, rcond=None)
    r = y - A @ q
    chi2 = np.sum((r / sig) ** 2)
    cov = np.linalg.inv((A / sig[:, None]).T @ (A / sig[:, None]))
    return q, np.sqrt(np.diag(cov)), r, chi2


for orb in ["own_epoch_astrometry", "gaia_nss_tp_shifted"]:
    pred = df[f"pred_{orb}"].to_numpy()
    print("\n=====", orb, "=====")
    for label, mask in [
        ("primary", df.type == "p"),
        ("secondary", df.type == "s"),
        ("both", np.ones(len(df), dtype=bool)),
    ]:
        y = df.loc[mask, "oc_seconds"].to_numpy()
        sig = df.loc[mask, "err_seconds"].to_numpy()
        t = df.loc[mask, "time_btjd"].to_numpy() - df["time_btjd"].mean()
        pr = pred[mask]
        q, se, r, chi2 = fit(y, sig, [np.ones(mask.sum()), t, pr])
        red = chi2 / max(1, mask.sum() - 3)
        print(
            f"{label:9s} n={mask.sum():2d} scale={q[2]:.3f} +- {se[2]:.3f}"
            f" (scaled +- {se[2]*np.sqrt(max(red,1)):.3f}) chi2={chi2:.1f} red={red:.2f}"
            f" rms={r.std():.1f} s  ptp_obs={np.ptp(y):.1f} ptp_zt={np.ptp(pr):.1f}"
        )
        q0, se0, r0, chi20 = fit(y, sig, [np.ones(mask.sum()), t])
        print(
            f"          linear only chi2={chi20:.1f}, delta-chi2={chi20-chi2:.1f}"
            f" (dof 1), rms={r0.std():.1f} s"
        )
    # sinusoidal fit with free amplitude/phase
    P = 420.799 if orb.startswith("gaia") else 420.542
    w = 2 * np.pi / P
    t0 = df["time_btjd"].to_numpy()
    y = df["oc_seconds"].to_numpy()
    sig = df["err_seconds"].to_numpy()
    tm = t0.mean()
    q, se, r, chi2 = fit(y, sig, [np.ones(len(t0)), t0 - tm, np.cos(w*t0), np.sin(w*t0)])
    amp = np.hypot(q[2], q[3])
    print(f"sinusoid P={P}: amp={amp:.1f} s, p2p={2*amp:.1f}, phase={np.arctan2(q[3],q[2]):.3f}, chi2={chi2:.1f} rms={r.std():.1f}")
    print("  expected a_phot sin i / c =",
          (df[f"pred_{orb}"].to_numpy().max() / np.sin(np.radians(75.997)))
          if False else "(see below)")
print("\nFor reference: a0/plx * sin i * 499.005 s/AU")
for orb, a0, plx, inc in [
    ("own", 1.592089, 2.930993, 75.9414),
    ("nss", 1.5913845197275338, 2.9295209288996, 75.99740349483943),
]:
    print(orb, (a0 / plx) * np.sin(np.radians(inc)) * 499.0047838, "s semi-amplitude; p2p",
          2 * (a0 / plx) * np.sin(np.radians(inc)) * 499.0047838)
print("\nO-C table:")
print(df[["sector", "type", "time_btjd", "oc_seconds", "err_seconds",
          "pred_own_epoch_astrometry"]].round(1).to_string(index=False))
