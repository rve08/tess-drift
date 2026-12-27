"""62-ds-a: 3-body sky geometry for the third-star dips (exploration + fit)."""
from __future__ import annotations

import numpy as np

# own adopted parameters (will be updated from files)
P_IN = 2.77532349
T0_IN = 1683.874989
I_IN = np.deg2rad(87.817366)
P_OUT = 133.4838
E_OUT = 0.1329
OM_OUT = np.deg2rad(275.80)
TP_OUT = 987.99
I_OUT = np.deg2rad(90.705158)
OMEGA_OUT = np.deg2rad(12.067741)
M_A, M_B, M_C = 2.088, 1.696, 1.0
R_A, R_B, R_C = 1.68, 1.55, 1.25
RSUN_AU = 1 / 215.032


def orbit_xyz(t, P, e, om, Tp, inc, Om, a, sign=1):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = a * (1 - e * e) / (1 + e * np.cos(nu))
    u = nu + om
    X = r * (np.cos(Om) * np.cos(u) - np.sin(Om) * np.sin(u) * np.cos(inc))
    Y = r * (np.sin(Om) * np.cos(u) + np.cos(Om) * np.sin(u) * np.cos(inc))
    Z = r * np.sin(u) * np.sin(inc)
    return sign * X, sign * Y, sign * Z


def positions(t, theta_in, sign_in=1, sign_out=1, M_C_=None, R_C_=None):
    MC = M_C if M_C_ is None else M_C_
    RC = R_C if R_C_ is None else R_C_
    Mtot = M_A + M_B + MC
    Mp = M_A + M_B
    a_out = (Mtot * (P_OUT / 365.25)**2)**(1 / 3) * 215.032  # R_sun (Kepler in AU)
    a_in = (Mp * (P_IN / 365.25)**2)**(1 / 3) * 215.032
    aA = a_in * M_B / Mp
    aB = a_in * M_A / Mp
    X3, Y3, Z3 = orbit_xyz(t, P_OUT, E_OUT, OM_OUT, TP_OUT, I_OUT, OMEGA_OUT,
                           a_out, sign_out)
    u = 2 * np.pi * (t - T0_IN) / P_IN + np.pi / 2
    # star A sky position (circular inner orbit): u shifts at T0 -> u=pi/2;
    # sky formula with omega_in effectively 0
    ca = np.cos(theta_in); sa = np.sin(theta_in)
    XA = sign_in * aA * (ca * np.cos(u) - sa * np.sin(u) * np.cos(I_IN))
    YA = sign_in * aA * (sa * np.cos(u) + ca * np.sin(u) * np.cos(I_IN))
    XB = -sign_in * aB * (ca * np.cos(u) - sa * np.sin(u) * np.cos(I_IN))
    YB = -sign_in * aB * (sa * np.cos(u) + ca * np.sin(u) * np.cos(I_IN))
    return dict(XA=XA, YA=YA, XB=XB, YB=YB, X3=X3, Y3=Y3, Z3=Z3, a_out=a_out, a_in=a_in,
                aA=aA, aB=aB)


def dips(tgrid, theta_in, sign_in=1, sign_out=1, R_C_=None):
    p = positions(tgrid, theta_in, sign_in, sign_out, R_C_=R_C_)
    RC = R_C if R_C_ is None else R_C_
    dA = np.hypot(p["X3"] - p["XA"], p["Y3"] - p["YA"])
    dB = np.hypot(p["X3"] - p["XB"], p["Y3"] - p["YB"])
    return dA, dB


if __name__ == "__main__":
    tg = np.arange(2788.0, 2793.0, 0.002)
    for sign_out in [+1, -1]:
        for sign_in in [+1, -1]:
            best = None
            for th in np.deg2rad(np.arange(0, 360, 2)):
                dA, dB = dips(tg, th, sign_in, sign_out)
                # minima of each separation
                for d, Rj in [(dA, R_A), (dB, R_B)]:
                    if d.min() < R_C + Rj:
                        if best is None or d.min() < best[0]:
                            best = (d.min(), np.degrees(th), tg[np.argmin(d)], "A" if d is dA else "B")
            print("sign_out", sign_out, "sign_in", sign_in, "best", best)
            if best:
                dA, dB = dips(tg, np.deg2rad(best[1]), sign_in, sign_out)
                print("   near:", [(round(tg[i], 3), round(dA[i], 2), round(dB[i], 2)) for i in range(0, len(tg), 250)])
