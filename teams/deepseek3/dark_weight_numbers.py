"""Collect the final TESS-clock and mass-budget numbers for job 46."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "dark_weight"
A = json.loads((TEAM / "dark_weight_astrometry_summary.json").read_text())
nss = pd.read_csv(D / "gaia" / "nss_two_body_orbit.csv").iloc[0]
g = pd.read_csv(D / "gaia" / "gaia_source.csv").iloc[0]
oc = pd.read_csv(TEAM / "dark_weight_tess_oc.csv")
P = float(nss.period); e = float(nss.eccentricity); tp = 936.875 + float(nss.t_periastron)
t = oc.t_mean.to_numpy(); y = oc.delay_s.to_numpy()
M = 2 * np.pi * (t - tp) / P
E = M.copy()
for _ in range(30):
    E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
b1 = np.cos(E) - e; b2 = np.sqrt(1 - e * e) * np.sin(E); xc = (t - t.mean()) / 1000
X = np.column_stack([np.ones(len(t)), xc, xc**2, b1, b2])
co = np.linalg.lstsq(X, y, rcond=None)[0]
r = y - X @ co
cov = np.linalg.inv(X.T @ X) * float(r @ r) / (len(t) - 5)
C, Dd = co[-2:]
amp = float(np.hypot(C, Dd * np.sqrt(1 - e * e)))
grad = np.array([C, Dd * (1 - e * e)]) / amp
amp_err = float(np.sqrt(grad @ cov[-2:, -2:] @ grad))

plx = float(g.parallax) + float(g.tentative_parallax_bias)
a_var = float(A["fixed_a_var_mas"])
expected_amp = a_var / plx * 499.004783836 * np.sin(np.radians(float(nss.inclination)))
tess = dict(n=len(t), P_out=P, e=e, chi2_quad_only=float(np.sum((y - np.column_stack([np.ones(len(t)), xc, xc**2]) @ np.linalg.lstsq(np.column_stack([np.ones(len(t)), xc, xc**2]), y, rcond=None)[0]) ** 2)),
            chi2_quad_outer=float(r @ r), outer_amplitude_s=amp,
            outer_amplitude_err_s=amp_err, expected_from_astrometry_s=float(expected_amp),
            residual_rms_s=float(np.sqrt(np.mean(r * r))))
(TEAM / "dark_weight_tess_summary.json").write_text(json.dumps(tess, indent=2), encoding="utf-8")

rows = []
meanF = 189541.6632857143
Fcms = float(A["fixed_Fcms"])
Pyr = P / 365.25
for mp in [1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0]:
    f = lambda m: m / (mp + m) * ((mp + m) * Pyr**2) ** (1 / 3) - a_var / plx
    m3 = brentq(f, 1e-5, 100)
    q = m3 / (mp + m3)
    beta = q * Fcms / meanF
    rows.append(dict(M_pair_msun=mp, M_third_msun=m3, mass_ratio_third=q,
                     third_light_fraction=beta, M_total_msun=mp + m3))
pd.DataFrame(rows).to_csv(TEAM / "dark_weight_mass_budget.csv", index=False)
print(json.dumps(tess, indent=2))
print(pd.DataFrame(rows).to_string(index=False))
