"""Finalize the RV model comparison and uncertainty from the global optimum."""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from giant_rv import (
    OUT, SEED, TEAM, bounds, circular_fit, constant_fit, linear_fit, load,
    mass_function, nll, rv_model, solve_companion_mass, unpack,
)

ap = argparse.ArgumentParser()
ap.add_argument("--bootstrap", type=int, default=0)
args = ap.parse_args()

d = load()
t = d.t.to_numpy()
y = d.radial_velocity.to_numpy()
sig = d.radial_velocity_error.to_numpy()
n = len(t)
theta = np.load(OUT / "rv_global_theta.npy")
fun = float(nll(theta, t, y, sig))
P, tp, e, omega, K, gamma, jit = unpack(theta)
print("global", dict(P=P, tp=tp, e=e, omega_deg=np.degrees(omega) % 360, K=K,
                     gamma=gamma, jitter=jit, lnL=-fun), flush=True)

old_path = TEAM / "giant_rv_models.csv"
if old_path.exists():
    tab = pd.read_csv(old_path)
    tab = tab[~((tab.P - P).abs() < 1e-4)]
else:
    tab = pd.DataFrame()
row = dict(
    seed_P=np.nan, P=P, tp_BTJD=tp, e=e, omega_rad=omega,
    omega_deg=np.degrees(omega) % 360, K_kms=K, gamma_kms=gamma,
    jitter_kms=jit, lnL=-fun, BIC=7 * np.log(n) + 2 * fun,
    chi2_formal=float(np.sum(((y - rv_model(t, theta)) / sig) ** 2)),
    mass_function_msun=mass_function(P, K, e),
)
tab = pd.concat([pd.DataFrame([row]), tab], ignore_index=True)
tab = tab.sort_values("lnL", ascending=False).reset_index(drop=True)
tab.to_csv(old_path, index=False)
print(tab.head(8).to_string(index=False), flush=True)

# Comparison models
cpar, cfun = constant_fit(t, y, sig)
lpar, lfun = linear_fit(t, y, sig)
cipar, cifun = circular_fit(t, y, sig)
models = [
    dict(model="constant", k=2, lnL=-cfun, BIC=2 * np.log(n) + 2 * cfun),
    dict(model="linear", k=3, lnL=-lfun, BIC=3 * np.log(n) + 2 * lfun),
    dict(model="circular_sinusoid", k=5, lnL=-cifun, BIC=5 * np.log(n) + 2 * cifun),
    dict(model="eccentric_Keplerian", k=7, lnL=-fun, BIC=7 * np.log(n) + 2 * fun),
]
mtab = pd.DataFrame(models)
mtab["dBIC_vs_best"] = mtab.BIC - (7 * np.log(n) + 2 * fun)
mtab.to_csv(TEAM / "giant_rv_model_comparison.csv", index=False)
print(mtab.to_string(index=False), flush=True)

fm = float(mass_function(P, K, e))
summary = dict(
    n_rv=n, span_days=float(t.max() - t.min()), P=float(P), tp_BTJD=float(tp),
    e=float(e), omega_rad=float(omega), omega_deg=float(np.degrees(omega) % 360),
    K=float(K), gamma=float(gamma), jitter=float(jit), lnL=float(-fun),
    chi2_formal=float(np.sum(((y - rv_model(t, theta)) / sig) ** 2)), dof=n - 7,
    BIC=float(7 * np.log(n) + 2 * fun), mass_function=fm, f_m_solar=fm,
)
for m1 in (0.5, 1.0, 3.0, 7.0, 9.0):
    summary[f"m2_for_m1_{m1}"] = float(solve_companion_mass(fm, m1))
(OUT / "rv_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2), flush=True)

if args.bootstrap > 0:
    rng = np.random.default_rng(SEED + 41)
    mu = rv_model(t, theta)
    j = np.exp(theta[6])
    rows = []
    bnds = bounds()
    for b in range(args.bootstrap):
        yb = mu + rng.normal(0, np.sqrt(sig * sig + j * j))
        rb = minimize(
            nll, theta, args=(t, yb, sig), method="L-BFGS-B", bounds=bnds,
            options={"maxiter": 1500, "ftol": 1e-12, "gtol": 1e-7, "maxls": 60},
        )
        Pb, tpb, eb, omegab, Kb, gamb, jitb = unpack(rb.x)
        rows.append((Pb, tpb, eb, omegab, Kb, gamb, jitb,
                     mass_function(Pb, Kb, eb), float(-rb.fun), rb.success))
        if (b + 1) % 100 == 0:
            print("bootstrap", b + 1, "ok", sum(r[-1] for r in rows), flush=True)
    bdf = pd.DataFrame(
        rows, columns=["P", "tp_BTJD", "e", "omega_rad", "K_kms", "gamma_kms",
                       "jitter_kms", "mass_function", "lnL", "success"]
    )
    bdf.to_csv(TEAM / "giant_rv_bootstrap.csv", index=False)
    good = bdf[bdf.success & (bdf.lnL > bdf.lnL.max() - 30)]
    print("bootstrap good", len(good), "of", len(bdf), flush=True)
    print(good.describe(percentiles=[0.025, 0.16, 0.5, 0.84, 0.975]).to_string(), flush=True)
