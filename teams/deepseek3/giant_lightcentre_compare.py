"""Compare the epoch-astrometry light-centre orbit with the RV two-body orbit."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from giant_astrometry import (
    D, GAIA, TEAM, design_null, fit_linear, load_epoch, orbit_design,
)

V, skipped = load_epoch()
raw = pd.read_csv(GAIA / "ASTROMETRY.csv")
pf = raw.loc[V.row, "parallax_factor_al"].to_numpy(float)
t = V.t.to_numpy(); w = V.w.to_numpy(); sig = V.sig.to_numpy(); psi = V.psi.to_numpy()
X0 = design_null(t, psi, pf, poly=1)
theta = np.load(D / "rv_global_theta.npy")
P = np.exp(theta[0]); tp = 800 + theta[1] * P; e = 0.95 / (1 + np.exp(-theta[2]))
Xo = orbit_design(t, psi, P, e=e, tp=tp)
q, r, chi2_free = fit_linear(np.column_stack([X0, Xo]), w, sig)
co = q[-4:]
a_phot = float(np.sqrt(np.sum(co**2)))
A = np.column_stack([X0, Xo]) / sig[:, None]
cov = np.linalg.inv(A.T @ A)
grad = co / a_phot
a_phot_err = float(np.sqrt(grad @ cov[-4:, -4:] @ grad))

rb = pd.read_csv(TEAM / "giant_rv_bootstrap.csv")
rb = rb[rb.success & (rb.lnL > rb.lnL.max() - 30)]
plx = 0.1744780157622431
a1_boot = (rb.K_kms * 86400 / 1.495978707e8) * rb.P * np.sqrt(1 - rb.e**2) / (2 * np.pi) * plx
a1 = float(np.median(a1_boot)); a1_err = float(a1_boot.std())
ratio = a_phot / a1
ratio_err = float(ratio * np.sqrt((a_phot_err / a_phot) ** 2 + (a1_err / a1) ** 2))


def chi_constrained(c):
    y = w - Xo @ c
    b = np.linalg.lstsq(X0 / sig[:, None], y / sig, rcond=None)[0]
    rr = X0 @ b + Xo @ c - w
    return float(np.sum((rr / sig) ** 2))


target_amp = a1
c0 = co / a_phot * target_amp
rr = minimize(
    chi_constrained, c0, method="SLSQP",
    constraints={"type": "eq", "fun": lambda c: c @ c - target_amp * target_amp},
    options={"ftol": 1e-12, "maxiter": 3000},
)
chi_dark = float(rr.fun)
a1_au = a1 / plx
Pyr = P / 365.25
f_ast = float(a1_au**3 / Pyr**2)
f_ast_phot = float((a_phot / plx) ** 3 / Pyr**2)
out = dict(
    n_transits=len(t), a_phot_mas=a_phot, a_phot_err_mas=a_phot_err,
    a1_rv_mas=a1, a1_rv_std_mas=a1_err, ratio=float(ratio),
    ratio_err=ratio_err, chi2_free=float(chi2_free), chi2_dark_amplitude=chi_dark,
    dchi2_amplitude_constraint=float(chi_dark - chi2_free),
    a1_au=a1_au, mass_function_from_rv_amplitude=f_ast,
    mass_function_if_a_phot_is_stellar_orbit=f_ast_phot,
    ratio_with_parallax_plus_0p03=a_phot / (a1 * (0.2044780157622431 / plx)),
)
(TEAM / "giant_lightcentre_compare.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
