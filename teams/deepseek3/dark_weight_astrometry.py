"""Own raw Gaia astrometry / brightness fit for job 46."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar

import giant_astrometry as ga
from two_bodies_lib import TEAM

D = TEAM / "cache" / "dark_weight" / "gaia"
ga.GAIA = D
V, skipped = ga.load_epoch()
rawA = pd.read_csv(D / "ASTROMETRY.csv")
V["transit_id"] = rawA.loc[V.row, "transit_id"].to_numpy()
PH = pd.read_csv(D / "PHOTOMETRY.csv")
M = V.merge(PH[["transit_id", "g_flux", "g_flux_error", "g_mag"]], on="transit_id", how="left")
M = M[np.isfinite(M.g_flux) & (M.g_flux > 0)].copy()
# gaia_astrometry.load_epoch added agis_source_excess_noise to each CCD and then
# averaged.  The excess is a per-transit source term, so undo that averaging
# by adding it once at transit level (same result, with no 1/sqrt(nCCD) loss).
sig_old = M.sig.to_numpy(float)
excess = M.excess.to_numpy(float)
sig = np.sqrt(sig_old**2 + (8/9) * excess**2)
t = M.t.to_numpy(); w = M.w.to_numpy()
psi = M.psi.to_numpy(); pf = rawA.loc[M.row, "parallax_factor_al"].to_numpy(float)
F = M.g_flux.to_numpy(float)
X0 = ga.design_null(t, psi, pf, poly=1)
q0, r0, chi0 = ga.fit_linear(X0, w, sig)
nss = pd.read_csv(D / "nss_two_body_orbit.csv").iloc[0]
Pcat = float(nss.period); ecat = float(nss.eccentricity); tpcat = 936.875 + float(nss.t_periastron)


def fit_fixed_shape(P=Pcat, e=ecat, tp=tpcat):
    Xo = ga.orbit_design(t, psi, P, e=e, tp=tp)
    # Constant-light model
    qc, rc, chic = ga.fit_linear(np.column_stack([X0, Xo]), w, sig)
    # Brightness weighted model with free F_cms
    def at(Fc):
        a = Fc / F - 1.0
        q, r, ch = ga.fit_linear(np.column_stack([X0, Xo * a[:, None]]), w, sig)
        return ch, q, r
    from scipy.optimize import minimize_scalar
    rr = minimize_scalar(lambda logF: at(np.exp(logF))[0], bounds=(np.log(3000), np.log(120000)),
                         method="bounded", options={"xatol": 1e-8})
    Fc = float(np.exp(rr.x)); ch, q, r = at(Fc)
    return dict(chi_const=float(chic), q_const=qc.tolist(), ampTI_const=float(np.linalg.norm(qc[-4:])),
                chi_bright=float(ch), Fcms=float(Fc), q_bright=q.tolist(),
                ampTI_bright=float(np.linalg.norm(q[-4:])), rms_bright=float(np.sqrt(np.mean(r * r))))


fixed = fit_fixed_shape()


def resid_free(x, use_bright=True):
    P, e, tp, Fc = np.exp(x[0]), x[1], x[2], x[3]
    Xo = ga.orbit_design(t, psi, P, e=e, tp=tp)
    if use_bright:
        X = np.column_stack([X0, Xo * (Fc / F - 1)[:, None]])
    else:
        X = np.column_stack([X0, Xo])
    _, r, _ = ga.fit_linear(X, w, sig)
    return r


best = None
for x0 in [np.array([np.log(Pcat), ecat, tpcat, fixed["Fcms"]]),
           np.array([np.log(Pcat), ecat, tpcat, 27880.0]),
           np.array([np.log(1179.0), .16, 540.0, 25000.0])]:
    sol = least_squares(resid_free, x0, bounds=([np.log(200), 0, tpcat - 500, 1000],
                                                 [np.log(3000), .8, tpcat + 500, 120000]),
                        max_nfev=1000, ftol=1e-12, xtol=1e-12, gtol=1e-12)
    if best is None or sol.cost < best.cost:
        best = sol
x = best.x
Pfit, efit, tpfit, Fcfit = np.exp(x[0]), x[1], x[2], x[3]
Xo = ga.orbit_design(t, psi, Pfit, e=efit, tp=tpfit)
qf, rf, chif = ga.fit_linear(np.column_stack([X0, Xo * (Fcfit / F - 1)[:, None]]), w, sig)
ampTI = float(np.linalg.norm(qf[-4:]))
i_nss = float(nss.inclination)
deproj = float(np.sqrt(1 + np.cos(np.radians(i_nss)) ** 2))
a_var = ampTI / deproj

# Confidence on F_cms with the catalog shape fixed: Delta chi2 = 1 roots.
gridF = np.exp(np.linspace(np.log(1000), np.log(150000), 600))
chis = []
for Fc in gridF:
    a = Fc / F - 1
    chis.append(ga.fit_linear(np.column_stack([X0, ga.orbit_design(t, psi, Pcat, e=ecat, tp=tpcat) * a[:, None]]), w, sig)[2])
chis = np.array(chis)
imin = int(np.argmin(chis)); target = chis[imin] + 1
below = np.where(chis <= target)[0]
loF, hiF = float(gridF[below.min()]), float(gridF[below.max()])

# Tests of the competing explanations.
tem = []
for e_in in [0.0, .05, .2]:
    Xi = ga.orbit_design(t, psi, 1 / 3.548205563503671, e=e_in, tp=0)
    _, _, ch = ga.fit_linear(np.column_stack([X0, Xi]), w, sig)
    tem.append(dict(inner_e=e_in, chi2=float(ch)))
best_fc = fixed["Fcms"]
vim = []
for Fc in [10000, 25000, 50000]:
    a = Fc / F - 1
    X = np.column_stack([X0, np.sin(np.radians(psi)) * a, np.cos(np.radians(psi)) * a])
    _, _, ch = ga.fit_linear(X, w, sig)
    vim.append(dict(Fcms=Fc, chi2=float(ch)))
out = dict(
    n=len(t), n_skipped=len(skipped), chi2_null=float(chi0), dof_null=len(t) - X0.shape[1],
    null_rms_mas=float(np.sqrt(np.mean(r0 * r0))), sig_median=float(np.median(sig)),
    Pcat=Pcat, ecat=ecat, tpcat_BTJD=tpcat, incl_nss=i_nss,
    fixed_p=Pcat, fixed_e=ecat, fixed_chi_const=fixed["chi_const"],
    fixed_ampTI_const=fixed["ampTI_const"], fixed_Fcms=fixed["Fcms"],
    fixed_chi_bright=fixed["chi_bright"], fixed_ampTI_bright=fixed["ampTI_bright"],
    fixed_a_var_mas=fixed["ampTI_bright"] / deproj,
    fixed_Fcms_CI_1sigma=[loF, hiF],
    free_P=float(Pfit), free_e=float(efit), free_tp_BTJD=float(tpfit),
    free_Fcms=float(Fcfit), free_chi2=float(chif), free_ampTI=ampTI,
    free_a_var_mas=float(a_var), free_rms_mas=float(np.sqrt(np.mean(rf * rf))),
    inner_orbit_tests=tem,
    vim_only_tests=vim,
)
(TEAM / "dark_weight_astrometry_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
