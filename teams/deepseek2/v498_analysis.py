"""Fit the Gaia outer-orbit shapes to the V498 Cygni eclipse O-C data."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize

TEAM = pathlib.Path(__file__).resolve().parent
DF = pd.read_csv(TEAM / "v498_oc_pdcsap.csv")

# Gaia DR4 nss_two_body_orbit row (source 2061233871414590208)
POUT = 291.2610943199075
POUT_ERR = 1.2296025
EOUT = 0.6901771607273511
EOUT_ERR = 0.16266425
OMEGA = np.radians(151.5268757306738)
TPERI = 936.875 - 130.80697696029938  # t_periastron days since J2017.5 -> BTJD TCB
TPERI_ERR = 5.656864


def anomaly(t, P=POUT, e=EOUT, tp=TPERI):
    l = (2 * np.pi * (t - tp) / P) % (2 * np.pi)
    E = l.copy()
    for _ in range(60):
        dE = (E - e * np.sin(E) - l) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-14:
            break
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return v, l


def shapes(t, P=POUT, e=EOUT, omega=OMEGA, tp=TPERI):
    v, l = anomaly(t, P, e, tp)
    G = (1 - e * e) * np.sin(v + omega) / (1 + e * np.cos(v)) + e * np.sin(omega)
    M = v - l + e * np.sin(v)
    return G, M


def design(t, P=POUT, e=EOUT, omega=OMEGA, tp=TPERI, include_M=True):
    G, M = shapes(t, P, e, omega, tp)
    tm = 2600.0
    cols = [np.ones_like(t), (t - tm) / 365.25, G]
    if include_M:
        cols.append(M)
    return np.array(cols).T


def fit_linear(t, y, sig, P=POUT, e=EOUT, omega=OMEGA, tp=TPERI, include_M=True, weighted=True):
    X = design(t, P, e, omega, tp, include_M)
    if weighted:
        q, *_ = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)
        r = y - X @ q
        return q, r, np.sum((r / sig) ** 2)
    q, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ q
    return q, r, np.sum(r * r)


def get_pair(pair, typ=None):
    m = (DF.pair == pair).to_numpy().copy()
    if typ is not None:
        m &= (DF.type == typ).to_numpy().copy()
    return (DF.time_btjd.to_numpy()[m], DF.oc_seconds.to_numpy()[m],
            DF.err_seconds.to_numpy()[m])


if __name__ == "__main__":
    print("Gaia: P %.3f +- %.3f  tp %.1f +- %.1f  e %.3f  omega %.1f"
          % (POUT, POUT_ERR, TPERI, TPERI_ERR, EOUT, np.degrees(OMEGA)))
    for pair in ("A", "B"):
        t, y, sig = get_pair(pair)
        print(f"\n=== pair {pair}: n={len(t)} ===")
        for label, cols in [("linear", (False, False)), ("+G", (True, False)), ("+G+M", (True, True))]:
            tm = 2600.0
            X = np.c_[np.ones_like(t), (t - tm) / 365.25]
            if label != "linear":
                G, M = shapes(t)
                X = np.c_[X, G]
                if label == "+G+M":
                    X = np.c_[X, M]
            for weighted in (True, False):
                if weighted:
                    q, *_ = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)
                    r = y - X @ q
                    stat = np.sum((r / sig) ** 2)
                else:
                    q, *_ = np.linalg.lstsq(X, y, rcond=None)
                    r = y - X @ q
                    stat = np.sum(r * r)
                print(f"  {label:7s} {'w' if weighted else 'u'} rms={r.std():6.1f} stat={stat:.1f} "
                      f"q={np.round(q, 2)}")
        # scan P_out, tp within +-2 sigma for unweighted rms (with G+M)
        best = None
        for dP in np.linspace(-2 * POUT_ERR, 2 * POUT_ERR, 21):
            for dtp in np.linspace(-2 * TPERI_ERR, 2 * TPERI_ERR, 21):
                q, r, _ = fit_linear(t, y, sig, POUT + dP, EOUT, OMEGA, TPERI + dtp,
                                     include_M=True, weighted=False)
                rms = r.std()
                if best is None or rms < best[0]:
                    best = (rms, POUT + dP, TPERI + dtp, q)
        print("  best within 2 sigma (unweighted): rms %.1f P %.2f tp %.1f q %s"
              % (best[0], best[1], best[2], np.round(best[3], 1)))
        # primary only, same scan
        tp_, yp, sigp = get_pair(pair, "p")
        bestp = None
        for dP in np.linspace(-2 * POUT_ERR, 2 * POUT_ERR, 21):
            for dtp in np.linspace(-2 * TPERI_ERR, 2 * TPERI_ERR, 21):
                q, r, _ = fit_linear(tp_, yp, sigp, POUT + dP, EOUT, OMEGA, TPERI + dtp,
                                     include_M=True, weighted=False)
                rms = r.std()
                if bestp is None or rms < bestp[0]:
                    bestp = (rms, POUT + dP, TPERI + dtp, q)
        print("  primary only best within 2 sigma: rms %.1f P %.2f tp %.1f q %s"
              % (bestp[0], bestp[1], bestp[2], np.round(bestp[3], 1)))
