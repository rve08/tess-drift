"""Fit the TESS eclipse O-C to the Gaia outer orbit (light-time effect)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
LIGHT_DAY = 86400.0 / 499.0047838  # AU per light-day
AU_LIGHT_S = 499.0047838


def E_of_time(t, P, tp, e):
    M = (2 * np.pi * (t - tp) / P) % (2 * np.pi)
    E = M.copy()
    for _ in range(40):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    return E


def true_anomaly(t, P, tp, e):
    E = E_of_time(t, P, tp, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def light_time_seconds(t, orbit, sign=1.0):
    """z/c in seconds (z along the line of sight, away from observer positive)."""
    P, e, tp, omega, i, a0_mas, plx_mas = orbit
    nu = true_anomaly(t, P, tp, e)
    a_au = a0_mas / plx_mas
    z_au = sign * a_au * np.sin(i) * (1 - e * e) / (1 + e * np.cos(nu)) * np.sin(nu + omega)
    return z_au * AU_LIGHT_S


def simple_kepler_model(t, P, e, tp, omega, i, a0_mas, plx_mas, sign=1.0):
    return light_time_seconds(t, (P, e, tp, omega, i, a0_mas, plx_mas), sign=sign)


ORBITS = {
    "own_epoch_astrometry": dict(
        P=420.542187, e=0.154249071, tp=-2363.01311,
        omega=np.radians(64.02793), i=np.radians(75.9414),
        a0=1.592089, plx=2.930993,
    ),
    "gaia_nss_tp_shifted": dict(
        P=420.7989607671729, e=0.15349181084416819, tp=-1739.5670888072818 + 420.7989607671729 / 2,
        omega=np.radians(62.631627205060695), i=np.radians(75.99740349483943),
        a0=1.5913845197275338, plx=2.9295209288996,
    ),
}


def fit_linear(t, y, sig, X):
    q, *_ = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)
    r = y - X @ q
    chi2 = np.sum((r / sig) ** 2)
    cov = np.linalg.inv((X / sig[:, None]).T @ (X / sig[:, None]))
    return q, r, chi2, cov


if __name__ == "__main__":
    df = pd.read_csv(TEAM / "tess_oc_pdcsap.csv")
    t = df["time_btjd"].to_numpy(float)
    y = df["oc_seconds"].to_numpy(float)
    sig = df["err_seconds"].to_numpy(float)
    typ = df["type"].to_numpy()
    n = df["cycle"].to_numpy(float)
    tm = t.mean()

    print("n =", len(t), " median err =", np.median(sig))
    for name, o in ORBITS.items():
        print("\n=== orbit", name, "===")
        z = simple_kepler_model(t, o["P"], o["e"], o["tp"], o["omega"], o["i"], o["a0"], o["plx"])
        print("predicted light-time range over the data: %.1f s; peak-to-peak %.1f s"
              % (np.ptp(z), np.ptp(z)))
        # projection of z on a straight line (as the linear ephemeris would remove)
        ones = np.ones(len(t))
        Xlin = np.c_[ones, (typ == "s").astype(float), n]
        for sign in (1, -1):
            # fit measured times directly: t = T0p + dT0s*I_s + P*n + scale*z
            X = np.c_[Xlin, sign * z]
            q, r, chi2, cov = fit_linear(t, t, sig, X)
            s_scale = q[3]
            err_scale = np.sqrt(cov[3, 3])
            red = chi2 / (len(t) - 4)
            print("direct time fit sign %+d: scale=%.3f +- %.3f  chi2=%.1f red=%.1f rms=%.1f s"
                  % (sign, s_scale, err_scale, chi2, red, r.std() * 86400))
        # fit O-C against z with a constant + slope + scale
        X2 = np.c_[ones, (t - tm), z]
        q2, r2, chi22, cov2 = fit_linear(t, y, sig, X2)
        print("O-C vs z: scale=%.3f +- %.3f chi2=%.1f rms=%.1f s"
              % (q2[2], np.sqrt(cov2[2, 2]), chi22, r2.std()))
        # linear-only comparison
        q0, r0, chi20, _ = fit_linear(t, y, sig, np.c_[ones, t - tm])
        print("linear-only chi2=%.1f rms=%.1f s  (delta chi2 for z = %.1f)"
              % (chi20, r0.std(), chi20 - chi22))
        # best fit sinusoid at the same period (circular approximation): design in cos/sin
        w = 2 * np.pi / o["P"]
        Xs = np.c_[ones, t - tm, np.cos(w * t), np.sin(w * t)]
        qs, rs, chi2s, covs = fit_linear(t, y, sig, Xs)
        amp = np.hypot(qs[2], qs[3])
        print("sinusoid at P: amp=%.1f s (peak-to-peak %.1f), phase atan2=%.3f, chi2=%.1f"
              % (amp, 2 * amp, np.arctan2(qs[3], qs[2]), chi2s))
        # effective peak-to-peak after subtracting the best linear ephemeris
        # (fit t = T0p+dT0s + P n + A*z then report observed minus linear)
        X = np.c_[Xlin, z]
        q, *_ = fit_linear(t, t, sig, X)
        oc_lin = (t - Xlin @ q[:3]) * 86400.0
        pred = q[3] * z
        # project prediction through the same linear fit design
        Xlin2 = np.c_[ones, (typ == "s").astype(float), n]
        ql, *_ = fit_linear(t, pred, np.ones_like(sig), Xlin2)
        pred_lin = pred - Xlin2 @ ql
        print("fitted light-time peak-to-peak after linear subtraction: %.1f s; "
              "observed O-C peak-to-peak: %.1f s; ratio %.3f"
              % (np.ptp(pred_lin), np.ptp(oc_lin), np.ptp(oc_lin) / np.ptp(pred_lin)))
        df[f"pred_{name}"] = z
        df[f"oc_lin_{name}"] = oc_lin
    df.to_csv(TEAM / "tess_oc_with_pred.csv", index=False)
