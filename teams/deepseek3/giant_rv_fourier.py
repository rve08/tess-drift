"""Fourier-series and ripple-sensitivity summaries for the Gaia RVs."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from giant_rv import OUT, TEAM, load, mass_function, nll, unpack

d = load()
t = d.t.to_numpy(); y = d.radial_velocity.to_numpy(); err = d.radial_velocity_error.to_numpy()
theta = np.load(OUT / "rv_global_theta.npy")
lnl_kep = -float(nll(theta, t, y, err))
rows = []
for K in range(1, 7):
    def obj(x):
        P = np.exp(x[0]); jit = np.exp(x[1])
        ph = 2 * np.pi * (t - 800) / P
        cols = [np.ones(len(t))]
        for k in range(1, K + 1):
            cols += [np.cos(k * ph), np.sin(k * ph)]
        X = np.column_stack(cols)
        sig = np.sqrt(err**2 + jit**2)
        q = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)[0]
        r = y - X @ q
        return 0.5 * float(np.sum(r * r / sig**2 + np.log(2 * np.pi * sig**2)))
    best = None
    for P0 in [297.5, 298.7, 299.3, 300.5]:
        rr = minimize(obj, [np.log(P0), np.log(5)], method="Nelder-Mead",
                      options={"maxiter": 3000, "xatol": 1e-11, "fatol": 1e-10})
        if best is None or rr.fun < best.fun:
            best = rr
    P = np.exp(best.x[0]); jit = np.exp(best.x[1]); ph = 2 * np.pi * (t - 800) / P
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        cols += [np.cos(k * ph), np.sin(k * ph)]
    X = np.column_stack(cols); sig = np.sqrt(err**2 + jit**2)
    q = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)[0]
    amps = [float(np.hypot(q[2 * k - 1], q[2 * k])) for k in range(1, K + 1)]
    kpar = 2 * K + 3  # P, jitter, constant, 2K coefficients
    bic = kpar * np.log(len(t)) - 2 * (-best.fun)
    rows.append(dict(model=f"fourier_{K}", P=P, jitter=jit, lnL=-float(best.fun),
                     k=kpar, BIC=bic, harmonic_amplitudes_kms=amps, success=best.success))
rows.append(dict(model="Keplerian", lnL=lnl_kep, k=7,
                 BIC=7 * np.log(len(t)) - 2 * lnl_kep))
tab = pd.DataFrame(rows)
tab.to_csv(TEAM / "giant_rv_fourier.csv", index=False)
print(tab.to_string(index=False), flush=True)
