"""62-ds-a: fit the inner pair's eclipse light curve with two limb-darkened discs.

Own photometry only (TESScut FFI aperture r=3 px).  Third-star dips masked.
Model: circular inner orbit, quadratic->linear limb darkening I=1-u(1-mu),
uniform? No: 1D radial integration of the occulted star's disc.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.polynomial.legendre import leggauss
from scipy.optimize import least_squares

import dm_sge_fold as F

TEAM, OUT = F.TEAM, F.OUT
SECTORS = F.SECTORS
P_FIX, T0_FIX = 2.77532231, 1683.87546
DIP_MASK = {54: [(2790.04, 2790.33), (2790.88, 2791.13)],
            81: [(3525.41, 3525.58), (3526.30, 3526.45)]}

# Gauss-Legendre nodes for the radial integral over the occulted star
RNODES, RW = leggauss(160)
RNODES = 0.5 * (RNODES + 1.0)
RW = 0.5 * RW
MU = np.sqrt(np.maximum(0.0, 1.0 - RNODES**2))


def blocked_fraction(x, rho, u):
    """Fraction of a limb-darkened unit disc blocked by a disc radius rho at sep x."""
    x = np.maximum(np.asarray(x, float), 1e-5)
    I = 1.0 - u * (1.0 - MU)          # (nr,)
    den = np.sum(I * RNODES * RW)
    cosalpha = (RNODES[None, :]**2 + x[:, None]**2 - rho**2) / (2.0 * RNODES[None, :] * x[:, None])
    frac = np.clip(np.arccos(np.clip(cosalpha, -1.0, 1.0)) / np.pi, 0.0, 1.0)
    num = np.sum(I[None, :] * frac * RNODES[None, :] * RW, axis=1)
    return num / den


def make_bins(ap="f2", mask="02048", nb=400):
    if isinstance(nb, dict):
        nbmap = nb
    else:
        nbmap = {s: nb for s in SECTORS}
    rows = []
    for sec in SECTORS:
        if nbmap.get(sec, 0) == 0:
            continue
        nb = nbmap[sec]
        t, y = F.load_own(sec, ap, mask)
        ph = ((t - T0_FIX) / P_FIX) % 1.0
        oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
        base = np.median(y[oot])
        y = y / base
        for lo, hi in DIP_MASK.get(sec, []):
            mm = (t > lo) & (t < hi)
            t, y = t[~mm], y[~mm]
        ph = ((t - T0_FIX) / P_FIX) % 1.0
        oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
        sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot])))
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        for i in range(nb):
            mm = bi == i
            n = mm.sum()
            if n == 0:
                continue
            rows.append(dict(sec=sec, phase=float(np.mean(ph[mm])), y=float(np.median(y[mm])),
                             n=int(n), sig=sig))
    return pd.DataFrame(rows)


def model(par, phase, secs, sec_list, mode="full"):
    k, ar1, bcen, f, third, u, ds = par[:7]
    shifts = np.zeros(len(secs))
    for j, s in enumerate(sec_list):
        shifts[secs == s] = par[7 + j]
    ph = (phase - shifts / P_FIX) % 1.0
    # decide primary/secondary by cos(2pi ph)>0 (ph near 0 / 0.5)
    x = np.sin(2 * np.pi * ph)
    c = np.cos(2 * np.pi * ph)
    s1 = np.sqrt((x / ar1)**2 + (bcen * c)**2)          # separation / R1
    # apply secondary-phase offset ds (days) only near secondary
    phase_sec = (phase - shifts / P_FIX - ds / P_FIX) % 1.0
    x2 = np.sin(2 * np.pi * phase_sec)
    c2 = np.cos(2 * np.pi * phase_sec)
    s2 = np.sqrt((x2 / ar1)**2 + (bcen * c2)**2)
    primary = c > 0
    out = np.ones(len(phase))
    if primary.any():
        b1 = blocked_fraction(s1[primary], k, u)
        out[primary] = 1.0 - (1.0 - third) * (1.0 / (1.0 + f)) * b1
    if (~primary).any():
        b2 = blocked_fraction(s2[~primary] / k, 1.0 / k, u)
        out[~primary] = 1.0 - (1.0 - third) * (f / (1.0 + f)) * b2
    return out


def fit(ap="f2", mask="02048", nb=400, per_sector=True):
    d = make_bins(ap, mask, nb=nb)
    secs = d.sec.to_numpy()
    phase = d.phase.to_numpy()
    sec_list = SECTORS if per_sector else []
    sig = d.sig.to_numpy()
    yvar = (1.2533 * sig / np.sqrt(d.n.to_numpy()))**2
    sig_bin = np.sqrt(yvar)
    p0 = [0.88, 0.1226, 0.311, 0.545, 0.05, 0.3, 0.0]
    if per_sector:
        p0 += [0.0] * len(sec_list)
    lo = [0.5, 0.06, 0.0, 0.1, 0.0, 0.0, -0.05] + ([-0.004] * len(sec_list) if per_sector else [])
    hi = [1.2, 0.25, 1.5, 3.0, 0.4, 1.0, 0.05] + ([0.004] * len(sec_list) if per_sector else [])
    p0 = np.clip(p0, np.array(lo) + 1e-6, np.array(hi) - 1e-6)

    def resid(p):
        return (model(p, phase, secs, sec_list) - d.y.to_numpy()) / sig_bin

    r = least_squares(resid, p0, bounds=(lo, hi), x_scale="jac", max_nfev=120, verbose=1)
    chi2 = np.sum(r.fun**2); dof = len(d) - len(p0); scale = chi2 / dof
    print("chi2", chi2, "dof", dof, "red", scale)
    names = ["k", "ar1", "bcen", "f", "third", "u", "ds"] + [f"shift_s{s}" for s in sec_list]
    cov = np.linalg.pinv(r.jac.T @ r.jac)
    print(pd.DataFrame({"name": names, "value": r.x, "err_scaled": np.sqrt(np.abs(np.diag(cov))) * np.sqrt(scale)}).to_string(index=False))
    d.to_csv(TEAM / f"dm_sge_shape_bins_{ap}_{mask}.csv", index=False)
    np.save(TEAM / f"dm_sge_shape_fit_{ap}_{mask}.npy", r.x)
    # derived
    k, ar1, bcen, f, third, u, ds = r.x[:7]
    inc = np.degrees(np.arccos(np.clip(bcen * ar1, -1, 1)))
    print(f"inc={inc:.3f} deg  R1/a={ar1:.5f} R2/a={k*ar1:.5f} sum={ar1*(1+k):.5f} "
          f"b_impact={bcen:.5f} f={f:.4f} third={third:.4f} u={u:.3f} ds={ds*86400:.1f}s")
    return r, d


if __name__ == "__main__":
    NBMAP = {14: 134, 40: 400, 54: 400, 80: 1200, 81: 1200}
    for ap, mask in [("f2", "02048"), ("f2", "0"), ("f1", "02048")]:
        r, d = fit(ap, mask, nb=NBMAP)
