"""Simple spherical uniform-disk eclipse model for the TESS light curve.

Used as an independent check of the Gaia DR4 eclipse geometry (radii ratio,
sum of radii in units of a, inclination) and of the luminosity ratio.
"""
from __future__ import annotations

import glob
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

import tess_timing as tt

TEAM = pathlib.Path(__file__).resolve().parent


def overlap_area(R, r, d):
    """Area of intersection of circles of radii R,r separated by d (vectorised)."""
    d = np.asarray(d, float)
    out = np.zeros_like(d)
    inner = d <= abs(R - r)
    out[inner] = np.pi * min(R, r) ** 2
    part = (d < R + r) & ~inner
    dd = d[part]
    ca = (dd * dd + R * R - r * r) / (2 * dd * R)
    cb = (dd * dd + r * r - R * R) / (2 * dd * r)
    out[part] = (
        R * R * np.arccos(np.clip(ca, -1, 1))
        + r * r * np.arccos(np.clip(cb, -1, 1))
        - 0.5 * np.sqrt(np.maximum(0.0, (-dd + R + r) * (dd + R - r) * (dd - R + r) * (dd + R + r)))
    )
    return out


def model_flux(u, R1, k, inc, f):
    """Normalised flux for circular orbit, uniform disks.

    u is phase from conjunction (cycles).  At u=0 the smaller star is in
    front if this phase was assigned 'secondary' (see call).
    Returns (flux relative to OOT, kind): kind 0 = star2 blocks star1 (deep),
    1 = star1 blocks star2 (shallow).
    """
    theta = 2 * np.pi * u
    d = np.sqrt(np.sin(theta) ** 2 + (np.cos(theta) * np.cos(inc)) ** 2)
    A = overlap_area(R1, k * R1, d)
    frac = A / (np.pi * R1 * R1)
    Ftot = 1.0 + f
    # star 2 in front blocks star1
    flux_deep = 1.0 - frac / Ftot
    # star 1 in front blocks star2
    flux_shallow = 1.0 - frac * f / (k * k * Ftot)
    return flux_deep, flux_shallow


def load_for_fit(cadence_max=400.0):
    oc = pd.read_csv(TEAM / "tess_oc_pdcsap.csv")
    det = pd.read_csv(TEAM / "tess_shift_detail_pdcsap.csv")
    sectors = tt.load_sectors("PDCSAP_FLUX")
    groups = []
    for z in sectors:
        if z["cadence"] > cadence_max:
            continue
        s = z["sector"]
        for typ, c in (("p", 0.0), ("s", 0.5)):
            row = oc[(oc.sector == s) & (oc.type == typ)]
            if not len(row):
                continue
            tmeas = float(row.time_btjd.iloc[0])
            u = ((z["t"] - tmeas) / tt.P + 0.5) % 1 - 0.5
            m = np.abs(u) < 0.07
            if m.sum() < 20:
                continue
            groups.append(dict(sector=s, typ=typ, u=u[m], y=z["y"][m]))
    return groups


def profile_fit(groups, p):
    k, r1, inc, f = p
    chis = []
    for g in groups:
        fd, fs = model_flux(g["u"], r1, k, inc, f)
        fm = fd if g["typ"] == "p" else fs
        # A constant and a linear slope are the only free baseline terms;
        # the eclipse-model amplitude is fixed to one (common photometric scale).
        A = np.c_[np.ones_like(g["u"]), g["u"]]
        q, *_ = np.linalg.lstsq(A, g["y"] - fm, rcond=None)
        r = g["y"] - fm - A @ q
        chis.append(r)
    return np.concatenate(chis)


if __name__ == "__main__":
    groups = load_for_fit(400.0)
    print("groups", len(groups), "points", sum(len(g["u"]) for g in groups))
    best = None
    for x0 in ([0.45, 0.20, 83.0, 0.15], [0.7, 0.16, 83.2, 0.1], [0.75, 0.165, 83.2, 0.088]):
        res = least_squares(
            lambda p: profile_fit(groups, [p[0], p[1], np.radians(p[2]), p[3]]),
            x0=x0,
            bounds=([0.2, 0.10, 70.0, 0.005], [0.95, 0.30, 89.9, 0.5]),
            x_scale=[0.1, 0.01, 1.0, 0.05],
            max_nfev=400,
        )
        print("start", x0, "->", res.x, "rms", np.std(res.fun), "cost", res.cost)
        if best is None or res.cost < best.cost:
            best = res
    k, r1, inc_deg, f = best.x
    r1 = best.x[1]
    k = best.x[0]
    inc_deg = best.x[2]
    f = best.x[3]
    print("BEST: k=R2/R1=%.4f R1/a=%.4f (R2/a=%.4f) i=%.2f deg f2/f1=%.4f"
          % (k, r1, k * r1, inc_deg, f))
    print("r1+r2=%.4f a  (R1+R2)/a" % (r1 * (1 + k)))
    print("T2/T1=(f/k^2)^(1/4)=%.3f" % ((f / k**2) ** 0.25))
    # errors from Jacobian with scaled residual
    J = best.jac
    dof = len(best.fun) - len(best.x) - 3 * len(groups)
    s2 = np.sum(best.fun**2) / dof
    cov = np.linalg.inv(J.T @ J) * s2
    print("errors:", np.sqrt(np.diag(cov)))
    print("dof approx", dof, "rms per point", np.sqrt(s2))
    # compare to Gaia DR4 NSS EclipsingSpectroSB1 values
    print("Gaia NSS: r_sphere_sum 0.28822, r_pole_sum .28424, i 83.196, "
          "T_ratio 1.5787, g_lum_ratio .08827")
