"""RV checks for stellar ripple: leave-fade-out and extra sinusoid tests."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from giant_rv import OUT, TEAM, bounds, load, nll, rv_model, unpack

d = load()
t = d.t.to_numpy(); y = d.radial_velocity.to_numpy(); sig = d.radial_velocity_error.to_numpy()
theta = np.load(OUT / "rv_global_theta.npy")
fun = float(nll(theta, t, y, sig))
P, tp, e, omega, K, gamma, jit = unpack(theta)
fits = pd.read_csv(TEAM / "giant_light_fits.csv")
lf = fits[(fits.dataset == "ASASSN_gV") & (fits.model == "generalized_gaussian")].iloc[0]
Pp, T0, wp, pp = float(lf.P), float(lf.T0), float(lf.w_phase), float(lf.p)
shape = np.exp(-((np.abs(((t - T0) / Pp + .5) % 1 - .5)) / wp) ** pp)
mask = shape <= 0.5

rec = dict(full=dict(P=P, tp=tp, e=e, omega_deg=np.degrees(omega) % 360,
                     K=K, gamma=gamma, jitter=jit, lnL=-fun, n=len(t)))

# 1. Drop RV visits inside half the fitted FWHM.
tm = t[mask]; ym = y[mask]; sm = sig[mask]
def nll_sub(th): return nll(th, tm, ym, sm)
rr = minimize(nll_sub, theta, method="L-BFGS-B", bounds=bounds(),
              options={"maxiter": 5000, "ftol": 1e-13, "gtol": 1e-8, "maxls": 80})
Ps, tps, es, oms, Ks, gammas, jits = unpack(rr.x)
rec["drop_in_fade"] = dict(P=Ps, tp=tps, e=es, omega_deg=np.degrees(oms) % 360,
                           K=Ks, gamma=gammas, jitter=jits, lnL=-float(rr.fun),
                           n=len(tm), dropped=int((~mask).sum()), success=rr.success)
print("drop", rec["drop_in_fade"], flush=True)

# 2. Add a free sinusoid at a fixed frequency (fade fundamental or first harmonic).
def fit_nuisance(Pextra, tag):
    def nll2(th):
        # th[7:9] are A cos + B sin at this independently fixed period.
        A, B = th[7], th[8]
        mu = rv_model(t, th[:7]) + A * np.cos(2 * np.pi * (t - 800) / Pextra) + B * np.sin(2 * np.pi * (t - 800) / Pextra)
        j = np.exp(th[6])
        v = sig**2 + j**2
        return 0.5 * float(np.sum((y - mu) ** 2 / v + np.log(2 * np.pi * v)))
    b = bounds() + [(-100.0, 100.0), (-100.0, 100.0)]
    x0 = np.r_[theta, 0.0, 0.0]
    res = minimize(nll2, x0, method="L-BFGS-B", bounds=b,
                   options={"maxiter": 5000, "ftol": 1e-13, "gtol": 1e-8, "maxls": 80})
    Pp2, tp2, e2, om2, K2, ga2, j2 = unpack(res.x[:7])
    A, B = res.x[7], res.x[8]
    info = dict(P=Pp2, tp=tp2, e=e2, omega_deg=np.degrees(om2) % 360,
                K=K2, gamma=ga2, jitter=j2, lnL=-float(res.fun),
                n=len(t), sinus_amp=float(np.hypot(A, B)), sinus_P=Pextra,
                sinus_A=A, sinus_B=B, success=res.success)
    # +2 extra parameters, chi2-like BIC change relative to full:
    info["dBIC_vs_full"] = 2 * np.log(len(t)) - 2 * (-res.fun + fun)
    rec[tag] = info
    print(tag, info, flush=True)

fit_nuisance(Pp, "plus_sin_Pphot")
fit_nuisance(Pp / 2, "plus_sin_Pphot_half")

(TEAM / "giant_rv_ripple.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
pd.DataFrame([dict(case=k, **{kk: vv for kk, vv in v.items()}) for k, v in rec.items()]).to_csv(
    TEAM / "giant_rv_ripple.csv", index=False
)
