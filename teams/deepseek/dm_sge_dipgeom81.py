"""62-ds-a: fit the s81 behind-dips with the s54 R3 and derive the third-star light fraction."""
from __future__ import annotations

import numpy as np
from scipy.optimize import least_squares

import dm_sge_shapefit as S

TEAM = __import__("pathlib").Path(__file__).resolve().parent
P_IN, T0_IN = 2.77532349, 1683.874989
A_A, A_B = 5.80, 7.12
RA, RB = 1.68, 1.55
LD = 0.33


def run(ap="f2", mask="02048", RC=0.953, freeRC=False):
    z = np.load(TEAM / "cache" / "dm_sge" / f"cleanresid_s0081_{ap}_{mask}.npz")
    ta, ra = z["t"], z["res"]; sig = float(z["sig"])
    m = ((ta > 3525.15) & (ta < 3525.70)) | ((ta > 3526.25) & (ta < 3526.55))
    t, y = ta[m], -ra[m]

    def model(p):
        if freeRC:
            Rc, c, v, b, phi, tc = p
        else:
            Rc = RC; c, v, b, phi, tc = p
        u = 2 * np.pi * (t - T0_IN) / P_IN + np.pi / 2
        ca = np.cos(u)
        xA = A_A * ca * np.cos(phi); yA = A_A * ca * np.sin(phi)
        xB = -A_B * ca * np.cos(phi); yB = -A_B * ca * np.sin(phi)
        x3 = v * (t - tc); y3 = b
        dA = np.hypot(x3 - xA, y3 - yA); dB = np.hypot(x3 - xB, y3 - yB)
        # third star (radius Rc) blocked by A or B: fraction of THIRD disc covered
        frA = S.blocked_fraction(np.maximum(dA / Rc, 1e-5), RA / Rc, LD)
        frB = S.blocked_fraction(np.maximum(dB / Rc, 1e-5), RB / Rc, LD)
        return c * (1 - (1 - frA) * (1 - frB))

    if freeRC:
        p0 = [0.95, 0.05, 8.8, 0.5, 0.0, 3525.9]
        lo = [0.4, 0.005, 2, 0, -np.pi, 3525.0]; hi = [2.5, 0.2, 25, 8, np.pi, 3527.0]
    else:
        p0 = [0.05, 8.8, 0.5, 0.0, 3525.9]
        lo = [0.005, 2, 0, -np.pi, 3525.0]; hi = [0.2, 25, 8, np.pi, 3527.0]
    best = None
    for v0 in [6, 9, 12]:
        for b0 in [0.3, 1.0, 2.0]:
            q0 = p0.copy(); q0[-4] = v0; q0[-3] = b0
            q0 = np.clip(q0, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
            r = least_squares(lambda p: (model(p) - y) / sig, q0, bounds=(lo, hi), x_scale="jac",
                              max_nfev=500)
            c2 = np.sum(r.fun**2)
            if best is None or c2 < best[0]:
                best = (c2, r.x)
    print("s81 %s %s freeRC=%s: chi2 %.1f n=%d red %.2f" %
          (ap, mask, freeRC, best[0], len(t), best[0] / max(1, len(t) - len(p0))))
    print("  params", np.round(best[1], 4))
    return best


if __name__ == "__main__":
    run("f2", "02048", 0.953, False)
    run("f1", "02048", 0.890, False)
    run("f2", "02048", 0.953, True)
    run("f2", "0", 0.953, False)
