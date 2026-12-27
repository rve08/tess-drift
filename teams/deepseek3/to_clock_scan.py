"""Job 72-ds3-a: linearized phase-clock scan of the full TESS light curve.

The null model is a Fourier template at the inner orbital frequency, a separate
constant per sector, and a free linear period drift.  For each trial outer
period we add two time-delay terms tau(t)=A sin(wt)+B cos(wt) and project them
onto the null-model tangent space.  This gives a fast likelihood-ratio scan.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from to_clock_test import (
    D, TEAM, P_OUT, E_OUT, TP_BTJD, OMEGA_OUT, K_OUT, SECTIONS, K_HARM, T0,
    FREQ, P_ORB, raw, SIG, fit_case, design_for_phase,
)

# use the null best fit (free linear phase drift)
NULL = fit_case("null")
COEF = NULL["coef"]
DRIFT = NULL["params"][0]  # seconds/day (time delay rate)
PHI = NULL["phase"]       # cycles, includes the fitted drift

# Flux template and derivative wrt phase (per cycle), from the null fit.
N_F = 2 * K_HARM
def template_and_deriv(phi):
    f = np.zeros(len(phi))
    fp = np.zeros(len(phi))
    for k in range(1, K_HARM + 1):
        a = 2 * np.pi * k * phi
        c = COEF[2 * (k - 1)]
        d = COEF[2 * (k - 1) + 1]
        f += c * np.cos(a) + d * np.sin(a)
        fp += (-c * np.sin(a) + d * np.cos(a)) * (2 * np.pi * k)
    return f, fp

TF, DTF = template_and_deriv(PHI)

T = np.concatenate([raw[s]["t"] for s in SECTIONS])
Y = np.concatenate([raw[s]["y"] for s in SECTIONS])
W = np.concatenate([np.full(len(raw[s]["t"]), 1.0 / SIG[i]) for i, s in enumerate(SECTIONS)])
ISEC = np.concatenate([np.full(len(raw[s]["t"]), i) for i, s in enumerate(SECTIONS)])
SEC = np.eye(len(SECTIONS))[ISEC]

# Null design: Fourier template, sector constants, and a linearized phase drift
# (coefficient = drift in seconds/day).
fourier = design_for_phase(PHI, ISEC)
X0 = np.column_stack([fourier, SEC,
                      DTF * (T - T0) / (P_ORB * 86400.0)])
# weights
X0w = X0 * W[:, None]
yw = Y * W
Q, R = np.linalg.qr(X0w, mode="reduced")
y_perp = yw - Q @ (Q.T @ yw)
rss0 = float(y_perp @ y_perp)
print("n", len(Y), "p", X0.shape, "null rss", rss0,
      "red", rss0 / (len(Y) - X0.shape[1]), "drift_s_per_day", DRIFT, flush=True)


def dchi2_for_period(Pout):
    """Two-parameter projected linear clock fit at one outer period."""
    om = 2 * np.pi / Pout
    tau_s = np.sin(om * (T - T0))
    tau_c = np.cos(om * (T - T0))
    # d(flux)/d(tau_sec): flux change for a time-shift tau_sec
    der = DTF / (P_ORB * 86400.0)
    C = np.column_stack([der * tau_s, der * tau_c]) * W[:, None]
    Cp = C - Q @ (Q.T @ C)
    # solve 2x2 least squares of y_perp on Cp
    G = Cp.T @ Cp
    h = Cp.T @ y_perp
    try:
        beta = np.linalg.solve(G, h)
        drss = float(h @ beta)
    except np.linalg.LinAlgError:
        return np.nan, np.zeros(2)
    return drss, beta


if __name__ == "__main__":
    dg, beta_g = dchi2_for_period(P_OUT)
    print("GAIA PERIOD", P_OUT, "dchi2", dg, "param_s", beta_g, flush=True)
    # dense local and broad period scan (10--60 d)
    Pgrid = np.geomspace(10.0, 60.0, 5000)
    vals = np.empty(len(Pgrid))
    for i, P in enumerate(Pgrid):
        vals[i], _ = dchi2_for_period(P)
    j = int(np.nanargmax(vals))
    print("SCAN max", Pgrid[j], "dchi2", vals[j], flush=True)
    # report local maxima
    loc = np.where((vals[1:-1] > vals[:-2]) & (vals[1:-1] > vals[2:]))[0] + 1
    loc = loc[np.argsort(vals[loc])[::-1]]
    for i in loc[:15]:
        print(f"peak P={Pgrid[i]:.5f} dchi2={vals[i]:.2f}", flush=True)
    # at exact Gaia period and nearby fine grid
    Pfine = np.linspace(P_OUT - 0.5, P_OUT + 0.5, 1001)
    vf = np.array([dchi2_for_period(P)[0] for P in Pfine])
    print("fine max", Pfine[np.nanargmax(vf)], np.nanmax(vf), flush=True)
    np.savez(TEAM / "tight_one_clock_scan.npz", Pgrid=Pgrid, dchi2=vals,
             Pfine=Pfine, dfine=vf, dchi2_gaia=dg, beta_gaia=beta_g,
             rss0=rss0, n=len(Y), npar=X0.shape[1], P_gaia=P_OUT,
             A_gaia=float(beta_g[0]), B_gaia=float(beta_g[1]),
             amp_gaia=float(np.hypot(*beta_g)),
             phase_gaia=float(np.arctan2(beta_g[1], beta_g[0])),
             drift=DRIFT, null_params=NULL["params"])
    # product with null residual and phase for plotting
    np.savez(TEAM / "tight_one_phase_data.npz", t=T, y=Y, w=W, sec=ISEC,
             phi=PHI, tf=TF, dtf=DTF, rss0=rss0)
