"""Full bounded global Keplerian search for the RV-only solution."""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution

from giant_rv import D, OUT, SEED, TEAM, bounds, fit_free, load, nll, rv_model, unpack

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=SEED + 17)
ap.add_argument("--maxiter", type=int, default=1800)
ap.add_argument("--tag", type=str, default="rv_global_theta")
args = ap.parse_args()

d = load()
t = d.t.to_numpy()
y = d.radial_velocity.to_numpy()
sig = d.radial_velocity_error.to_numpy()

res = differential_evolution(
    nll,
    args=(t, y, sig),
    bounds=bounds(),
    seed=args.seed,
    maxiter=args.maxiter,
    popsize=18,
    tol=1e-8,
    atol=1e-8,
    strategy="best1bin",
    mutation=(0.5, 1.0),
    recombination=0.8,
    polish=False,
    updating="immediate",
    workers=1,
    disp=False,
)
print("DE", res.fun, res.x, flush=True)
theta, fun, rr = fit_free(res.x, t, y, sig)
print("polished", fun, theta, flush=True)
P, tp, e, omega, K, gamma, jit = unpack(theta)
print(dict(P=P, tp=tp, e=e, omega_deg=np.degrees(omega) % 360, K=K, gamma=gamma, jitter=jit), flush=True)
rows = []
for i, th in enumerate([theta, res.x]):
    P, tp, e, omega, K, gamma, jit = unpack(th)
    rows.append(
        dict(P=P, tp_BTJD=tp, e=e, omega_rad=omega, omega_deg=np.degrees(omega) % 360,
             K_kms=K, gamma_kms=gamma, jitter_kms=jit)
    )
pd.DataFrame(rows).to_csv(TEAM / "giant_rv_global_candidates.csv", index=False)
(OUT / f"{args.tag}.json").write_text(
    json.dumps(dict(theta=theta.tolist(), nll=float(fun),
                    params=dict(P=float(P), tp=float(tp), e=float(e),
                                omega=float(omega), K=float(K), gamma=float(gamma),
                                jitter=float(jit))), indent=2),
    encoding="utf-8",
)
np.save(OUT / f"{args.tag}.npy", theta)
