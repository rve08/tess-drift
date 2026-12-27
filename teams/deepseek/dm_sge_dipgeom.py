"""62-ds-a: fit s54 dip pair for R3 under apertures / LD / radii variants."""
from __future__ import annotations

import numpy as np
from scipy.optimize import least_squares

import dm_sge_shapefit as S

TEAM = __import__("pathlib").Path(__file__).resolve().parent
P_IN, T0_IN = 2.77532349, 1683.874989


def load(ap="f2", mask="02048"):
    z = np.load(TEAM / "cache" / "dm_sge" / f"cleanresid_s0054_{ap}_{mask}.npz")
    t_all, res_all = z["t"], z["res"]
    m = ((t_all > 2789.98) & (t_all < 2790.38)) | ((t_all > 2790.82) & (t_all < 2791.125))
    return t_all[m], -res_all[m], float(z["sig"])


def run(ap="f2", mask="02048", RA=1.68, RB=1.55, aA=5.80, aB=7.12, afracA=0.580,
        afracB=0.360, LD=0.33, sig=None):
    t, y, osig = load(ap, mask)
    if sig is None:
        sig = osig

    def model(p):
        Rc, v, b, phi, tc = p
        u = 2 * np.pi * (t - T0_IN) / P_IN + np.pi / 2
        ca = np.cos(u)
        xA = aA * ca * np.cos(phi); yA = aA * ca * np.sin(phi)
        xB = -aB * ca * np.cos(phi); yB = -aB * ca * np.sin(phi)
        x3 = v * (t - tc); y3 = b
        dA = np.hypot(x3 - xA, y3 - yA); dB = np.hypot(x3 - xB, y3 - yB)
        frA = S.blocked_fraction(np.maximum(dA / RA, 1e-5), Rc / RA, LD)
        frB = S.blocked_fraction(np.maximum(dB / RB, 1e-5), Rc / RB, LD)
        return afracA * frA + afracB * frB

    best = None
    bounds = ([0.4, 2.0, 0.0, -np.pi, 2789.5], [2.5, 25.0, 10.0, np.pi, 2792.0])
    for phi0 in [-0.5, 0.0, 0.5]:
        for v0 in [6, 9, 12, 16]:
            pstart = [1.0, v0, 0.5, phi0, 2790.7]
            r = least_squares(lambda p: (model(p) - y) / sig, pstart, bounds=bounds,
                              x_scale="jac", max_nfev=400)
            c = np.sum(r.fun**2)
            if best is None or c < best[0]:
                best = (c, r.x)
    r = least_squares(lambda p: (model(p) - y) / sig, best[1], bounds=bounds, x_scale="jac")
    cov = np.linalg.inv(r.jac.T @ r.jac)
    err = np.sqrt(np.diag(cov)) * np.sqrt(max(1, np.sum(r.fun**2) / (len(t) - 5)))
    chi = np.sum(r.fun**2)
    print("%s %s: Rc %.3f+-%.3f v %.2f b %.2f phi %.1f tc %.3f chi2 %.1f/%d" %
          (ap, mask, r.x[0], err[0], r.x[1], r.x[2], np.degrees(r.x[3]), r.x[4], chi, len(t) - 5))
    return r.x, err


if __name__ == "__main__":
    out = {}
    out["main"] = run()
    out["f1"] = run("f1", "02048", RA=1.67, RB=1.59, afracA=(1 - 0.0974) / (1 + 0.6662),
                    afracB=(1 - 0.0974) * 0.6662 / (1 + 0.6662))
    out["f2_q0"] = run("f2", "0")
    out["claude2_radii"] = run(RA=1.68, RB=1.52)
    out["u05"] = run(LD=0.5)
    out["u02"] = run(LD=0.2)
    np.save(TEAM / "dm_sge_dipgeom_main.npy", out["main"][0])
