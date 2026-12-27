"""62-ds-a: inner-pair masses from Gaia DR4 EPOCH_PARAMETERS_RVS_DOUBLE (own fit)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
d = pd.read_csv(OUT / "RVS_DOUBLE.csv")
t = d.obs_time_rv.to_numpy(float) - 1802.5          # Gaia J2010 days -> BTJD
vraw1 = d.radial_velocity_primary.to_numpy(float)
vraw2 = d.radial_velocity_secondary.to_numpy(float)
eraw1 = d.radial_velocity_primary_error.to_numpy(float)
eraw2 = d.radial_velocity_secondary_error.to_numpy(float)
P_IN, T0_IN = 2.77532349, 1683.874989               # own eclipse-clock joint fit (outerfit3)
P_OUT, E_OUT, OM_OUT, TP_OUT = 133.252125, 0.08053, np.deg2rad(189.804535), 956.241149
SWAP = np.array([0, 0, 1, 0, 0, 0, 1, 0, 0, 0], bool)   # best label permutation (see below)


def outer_basis(tt):
    M = 2 * np.pi * (tt - TP_OUT) / P_OUT
    E = M.copy()
    for _ in range(40):
        E = E - (E - E_OUT * np.sin(E) - M) / (1 - E_OUT * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + E_OUT) * np.sin(E / 2), np.sqrt(1 - E_OUT) * np.cos(E / 2))
    return np.cos(nu + OM_OUT) + E_OUT * np.cos(OM_OUT)


def fit_for_mask(mask, add_outer=True, jitter=False):
    v1 = np.where(mask, vraw2, vraw1)
    v2 = np.where(mask, vraw1, vraw2)
    e1 = np.where(mask, eraw2, eraw1)
    e2 = np.where(mask, eraw1, eraw2)
    x = 2 * np.pi * (t - T0_IN) / P_IN
    ob = outer_basis(t) if add_outer else np.zeros_like(t)
    y = np.r_[v1, v2]; s = np.r_[e1, e2]
    if not jitter:
        A = np.column_stack([np.ones(20), np.r_[np.cos(x), np.zeros(10)], np.r_[np.sin(x), np.zeros(10)],
                             np.r_[np.zeros(10), np.cos(x)], np.r_[np.zeros(10), np.sin(x)],
                             np.r_[ob, ob]])
        w = 1.0 / s**2
        co = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        r = y - A @ co
        return co, r, s, None
    # nonlinear least squares with a common jitter
    def model(p):
        g, c1, s1, c2, s2, kp, jit = p
        vv1 = g + c1 * np.cos(x) + s1 * np.sin(x) + kp * ob
        vv2 = g + c2 * np.cos(x) + s2 * np.sin(x) + kp * ob
        sig1 = np.sqrt(e1**2 + jit**2); sig2 = np.sqrt(e2**2 + jit**2)
        return np.r_[(vv1 - v1) / sig1, (vv2 - v2) / sig2]
    p0 = np.r_[np.mean(y), 0, 100, 0, 100, 0, 3.0]
    r = least_squares(model, p0, x_scale="jac", max_nfev=2000)
    return r.x, r.fun, None, r


if __name__ == "__main__":
    # exhaustive label permutations with the linear model + outer term
    chi = []
    for bits in range(1024):
        m = np.array([(bits >> i) & 1 for i in range(10)], bool)
        co, r, s, _ = fit_for_mask(m, True, False)
        chi.append((np.sum((r / s)**2), bits))
    chi.sort()
    print("Best label variants (chi2, swapped epochs):")
    for c, b in chi[:8]:
        print("  chi2 %.1f  swaps %s  mask %s" % (c, bin(b), np.array([(b >> i) & 1 for i in range(10)])))
    bestbits = chi[0][1]
    mask = np.array([(bestbits >> i) & 1 for i in range(10)], bool)
    print("using swaps", mask.astype(int))

    co, res, s, r = fit_for_mask(mask, True, False)
    print("\nlinear fit (formal errors, outer term): chi2 %.1f" % np.sum((res / s)**2))
    names = ["gamma", "cos_H", "sin_H", "cos_L", "sin_L", "K_pair"]
    print(dict(zip(names, np.round(co, 2))))
    KH = np.hypot(co[1], co[2]); KL = np.hypot(co[3], co[4])
    print("K_H %.2f K_L %.2f  Ksum %.2f  K_ratio %.4f  Kpair %.2f" % (KH, KL, KH + KL, KH / KL, co[5]))
    # phase difference between the two curve maxima
    phH = np.arctan2(co[1], co[2]); phL = np.arctan2(co[3], co[4])
    print("phase maxima (rad) H %.3f L %.3f difference/pi %.3f" % (phH, phL, ((phH - phL) % (2 * np.pi)) / np.pi))

    from scipy.optimize import brentq
    v1 = np.where(mask, vraw2, vraw1); v2 = np.where(mask, vraw1, vraw2)
    e1 = np.where(mask, eraw2, eraw1); e2 = np.where(mask, eraw1, eraw2)
    x = 2 * np.pi * (t - T0_IN) / P_IN
    ob = outer_basis(t)
    A = np.column_stack([np.ones(20), np.r_[np.cos(x), np.zeros(10)], np.r_[np.sin(x), np.zeros(10)],
                         np.r_[np.zeros(10), np.cos(x)], np.r_[np.zeros(10), np.sin(x)], np.r_[ob, ob]])
    y = np.r_[v1, v2]; es = np.r_[e1, e2]
    sig = es.copy()
    jit = 0.0
    for _ in range(6):
        w = 1.0 / sig**2
        co = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        res = y - A @ co
        jit = brentq(lambda jj: np.sum(res**2 / (es**2 + jj**2)) - (20 - 6), 0.0, 100.0)
        sig = np.sqrt(es**2 + jit**2)
    chi2 = np.sum((res / sig)**2)
    cov = np.linalg.inv(A.T @ (A / (sig**2)[:, None]))
    xp = np.r_[co, jit]
    print("\nlinear WLS + fitted white jitter: jitter %.2f km/s, chi2 %.1f / %d dof" %
          (jit, chi2, 20 - 6))
    print("gamma %.2f cos/sin H %.2f %.2f cos/sin L %.2f %.2f Kpair %.2f" %
          (co[0], co[1], co[2], co[3], co[4], co[5]))
    KHj = np.hypot(co[1], co[2]); KLj = np.hypot(co[3], co[4])
    print("K_low %.2f K_high %.2f Ksum %.2f Kratio %.4f Kpair %.2f" %
          (KHj, KLj, KHj + KLj, KHj / KLj, co[5]))
    print("errors gamma,cosH,sinH,cosL,sinL,Kpair:", np.round(np.sqrt(np.diag(cov)), 2),
          "jitter fixed")
    # MC masses
    rng = np.random.default_rng(123)
    draws = rng.multivariate_normal(co, cov, 4000)
    KHd = np.hypot(draws[:, 1], draws[:, 2]); KLd = np.hypot(draws[:, 3], draws[:, 4])
    Ksum = KHd + KLd
    P = P_IN
    inc = np.deg2rad(87.817366); incerr = np.deg2rad(0.231922)
    sincub = np.sin(inc + rng.normal(0, incerr, len(draws)))**3
    Mtot = 1.036149e-7 * P * Ksum**3 / sincub
    fH = KHd / Ksum; fL = KLd / Ksum
    # after this mask, KHd is the LOW-K component (the heavier star), KLd the HIGH-K one
    M_lowK = Mtot * fL; M_highK = Mtot * fH
    for nm, a in [("Mtot", Mtot), ("M_lowK(heavier)", M_lowK), ("M_highK(lighter)", M_highK)]:
        print("%s = %.3f  sd %.3f  16-84 %.3f-%.3f" % (nm, np.median(a), a.std(),
              *np.percentile(a, [16, 84])))
    print("K_low %.2f +- %.2f  K_high %.2f +- %.2f  Kpair %.2f +- %.2f" %
          (np.median(KHd), KHd.std(), np.median(KLd), KLd.std(), np.median(draws[:, 5]), draws[:, 5].std()))
    pd.DataFrame(dict(K_low=KHd, K_high=KLd, Kpair=draws[:, 5], Mtot=Mtot,
                      M_lowK=M_lowK, M_highK=M_highK)).to_csv(
        TEAM / "dm_sge_rv_mass_draws.csv", index=False)
    np.save(TEAM / "dm_sge_rv_fit.npy", xp)
    np.save(TEAM / "dm_sge_rv_cov.npy", cov)
