"""Physical eclipse geometry for TIC 349202681 (job 52-ds-a).
Spherical stars, linear limb darkening in the eclipsed (background) star only,
Keplerian relative orbit, optionally precessing omega and changing cos(i).
Distances are in units of the relative semimajor axis a.
"""
import numpy as np
from scipy.special import roots_legendre

_LN2 = np.log(2.0)
# 128-node radial ring quadrature; the angular part of each ring is analytic.
# 48 nodes was demonstrably inaccurate for the small foreground disc at d=0.
_XR, _WR = roots_legendre(128)


def _quadrature(R):
    # map [-1,1] to [0,R]
    return 0.5 * R * (_XR + 1.0), 0.5 * R * _WR


def _covered_fraction(r, d, Rf):
    """Fraction of a ring of radius r, separated by d, inside a disc Rf."""
    out = np.zeros_like(d)
    if Rf <= 0:
        return out
    pos = d > 0
    dd = d[pos]
    # cosine of half angular width of the intersection arc
    c = (dd * dd + r * r - Rf * Rf) / (2.0 * dd * r)
    frac = np.where(c <= -1.0, 1.0, np.where(c >= 1.0, 0.0, np.arccos(np.clip(c, -1.0, 1.0)) / np.pi))
    out[pos] = frac
    # at d=0 the ring is either completely in or out
    out[~pos] = 1.0 if r <= Rf else 0.0
    return out


def overlap_fraction(d, Rb, Rf, u=0.5):
    """Fraction of the background star's total flux covered by a foreground disc.

    Linear LD I(mu)=1-u+u*mu.  The foreground is opaque, so its own LD does not
    matter.  d can be an array; Rb,Rf scalars.
    """
    d = np.asarray(d, float)
    rr, ww = _quadrature(Rb)
    # normalised radial intensity weight
    mu = np.sqrt(np.maximum(0.0, 1.0 - (rr / Rb) ** 2))
    I = 1.0 - u + u * mu
    denom = np.sum(ww * I * 2.0 * np.pi * rr)
    out = np.zeros_like(d)
    # only d < Rb+Rf can overlap
    inside = d < (Rb + Rf)
    idx = np.where(inside)[0]
    if len(idx) == 0:
        return out
    ds = d[idx]
    frac = np.zeros((len(ds), len(rr)))
    for j, rj in enumerate(rr):
        frac[:, j] = _covered_fraction(rj, ds, Rf)
    num = (frac * (ww * I * 2.0 * np.pi * rr)[None, :]).sum(axis=1)
    out[idx] = num / denom
    return out


def kepler_E(M, e):
    """Eccentric anomaly, Newton iteration vectorised; M in radians."""
    M = np.mod(M, 2.0 * np.pi)
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2.0 * M)
    for _ in range(12):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def orbit_fields(t, P, e, omega, cosi, Mref, tref):
    """Return r/a, true anomaly, u=omega+f, projected separation/a, z sign.

    omega,cosi can be arrays with the same shape as t (time-varying).
    """
    n = 2.0 * np.pi / P
    M = Mref + n * (t - tref)
    E = kepler_E(M, e)
    # true anomaly
    f = 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(0.5 * E),
                         np.sqrt(1.0 - e) * np.cos(0.5 * E))
    r = 1.0 - e * np.cos(E)  # a=1
    u = omega + f
    sini2 = np.maximum(0.0, 1.0 - cosi * cosi)
    dsky = r * np.sqrt(np.maximum(0.0, 1.0 - sini2 * np.sin(u) ** 2))
    zsign = np.sin(u)  # z proportional to sin(u)*sin(i); i near 90 deg
    return r, f, u, dsky, zsign


def depths(t, P, e, omega, cosi, Mref, tref, R1a, R2a, J, u_ld=0.5, exposure=0.0):
    """Model fractional eclipse depths (primary, secondary) at times t.

    If exposure >0 (days), average 5-point Gauss over the exposure.
    Returns (dp, ds): primary means background star1, secondary background star2.
    Outside eclipse both are zero.  The primary is the deeper one when R1>R2,J<1.
    """
    t = np.asarray(t, float)
    if exposure and exposure > 0:
        gx, gw = np.polynomial.legendre.leggauss(5)
        tt = t[:, None] + 0.5 * exposure * gx[None, :]
        oa = np.asarray(omega)
        ca = np.asarray(cosi)
        if oa.ndim:
            oa = np.broadcast_to(oa[:, None], tt.shape).ravel()
        else:
            oa = np.full(tt.size, float(oa))
        if ca.ndim:
            ca = np.broadcast_to(ca[:, None], tt.shape).ravel()
        else:
            ca = np.full(tt.size, float(ca))
        dp, ds = depths(tt.ravel(), P, e, oa, ca, Mref, tref, R1a, R2a, J, u_ld, 0.0)
        dp = (dp.reshape(t.shape[0], 5) * (0.5 * gw)[None, :]).sum(axis=1)
        ds = (ds.reshape(t.shape[0], 5) * (0.5 * gw)[None, :]).sum(axis=1)
        return dp, ds
    r, f, u, dsky, zsign = orbit_fields(t, P, e, omega, cosi, Mref, tref)
    F1 = np.pi * R1a * R1a * (1.0 - u_ld / 3.0)
    F2 = J * np.pi * R2a * R2a * (1.0 - u_ld / 3.0)
    tot = F1 + F2
    # outer eclipse only when dsky < sum; overlap_fraction handles it.
    oc1_bg = overlap_fraction(dsky, R1a, R2a, u_ld)  # star1 behind star2
    oc2_bg = overlap_fraction(dsky, R2a, R1a, u_ld)  # star2 behind star1
    dp = np.where(zsign > 0, oc1_bg * F1 / tot, 0.0)
    ds = np.where(zsign < 0, oc2_bg * F2 / tot, 0.0)
    return dp, ds
