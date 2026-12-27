"""62-ds-a: joint fit v3, direct eclipse times (P_in, T0, outer orbit).

t_ecl = T0 + P_in*n/2 + (secondary offset) + A_lt*zshape(t; P_out,e,omega,Tp)
and the two dip-pair mean times are outer-conjunction times + a free constant
geometric offset (only their difference constrains P_out, plus clock phase).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = pd.read_csv(TEAM / "dm_sge_timing2_f2_02048.csv")
tobs = D.tobs.to_numpy(); x = D.n.to_numpy() / 2.0
isp = (D.kind == "p").to_numpy()
SIG_OC = 17.0 / 86400.0
DIPS = np.array([2790.6039, 3525.9247])
SIG_DIP = 0.08
LO = [2.77530, 1683.86, 132.0, 0.0, 0.0, 800.0, -0.01, -0.01, -0.01, -5.0]
HI = [2.77534, 1683.89, 135.0, 0.4, 2 * np.pi, 1100.0, 0.01, 0.01, 0.01, 5.0]


def orbit(t, P, e, om, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = (1 - e * e) / (1 + e * np.cos(nu))
    return nu, r


def zshape(t, P, e, om, Tp):
    nu, r = orbit(t, P, e, om, Tp)
    return r * np.sin(nu + om)


def conj_closest(P, e, om, Tp, target):
    """u=nu+omega = 90 or 270 deg (cos u=0) nearest target; Newton in time."""
    nu, _ = orbit(np.array([target]), P, e, om, Tp)
    u = nu[0] + om
    best = None
    for ustar in [np.pi / 2, 3 * np.pi / 2]:
        k = round((u - ustar) / (2 * np.pi))
        ut = ustar + 2 * np.pi * k
        tt = target
        for _ in range(20):
            nu1, r1 = orbit(np.array([tt]), P, e, om, Tp)
            du_dt = (2 * np.pi / P) * (1 + e * np.cos(nu1[0]))**2 / (1 - e * e)**1.5
            d = (nu1[0] + om - ut) / du_dt
            tt -= d
            if abs(d) < 1e-9:
                break
        if best is None or abs(tt - target) < abs(best - target):
            best = tt
    return best


def resid(q, with_dips=True, sig_dip=SIG_DIP):
    Pin, T0, Pout, e, om, Tp, Amp_d, cp, cs, delta = q
    # centre offset: primary cp, secondary cs (clock zero point)
    r = tobs - (T0 + Pin * x + np.where(isp, cp, cs) + Amp_d * zshape(tobs, Pout, e, om, Tp))
    out = [r / SIG_OC]
    if with_dips:
        tc = np.array([conj_closest(Pout, e, om, Tp, DIPS[i] - delta) + delta for i in range(2)])
        out.append((tc - DIPS) / sig_dip)
    return np.concatenate(out)


def main():
    p0 = [2.77532315, 1683.8752, 133.8, 0.0805, np.deg2rad(189.8), 956.24,
          110.0 / 86400.0, 0.0, 0.0, 0.0]
    p0 = np.clip(p0, np.array(LO) + 1e-9, np.array(HI) - 1e-9)
    rc = least_squares(lambda q: resid(q, False), p0, bounds=(LO, HI), x_scale="jac",
                       max_nfev=1000)
    print("CLOCK-only chi2 %.1f rms %.2fs Pout %.4f e %.4f om %.2f Tp %.1f Amp %.1fs Pin %.8f T0 %.6f" %
          (np.sum(rc.fun**2), np.sqrt(np.mean((rc.fun * SIG_OC)**2)) * 86400,
           rc.x[2], rc.x[3], np.degrees(rc.x[4]), rc.x[5], rc.x[6] * 86400, rc.x[0], rc.x[1]))
    print("   offsets cp cs (s):", rc.x[7] * 86400, rc.x[8] * 86400)
    out = [rc]
    for sd in [0.04, 0.08, 0.15]:
        pj = rc.x.copy()
        rj = least_squares(lambda q: resid(q, True, sd), pj, bounds=(LO, HI), x_scale="jac",
                           max_nfev=1200)
        chi = np.sum(rj.fun**2)
        print("JOINT sigdip %.2f chi2 %.1f rms_oc %.2fs Pout %.4f e %.4f om %.2f Tp %.1f Amp %.1fs Pin %.8f" %
              (sd, chi, np.sqrt(np.mean((rj.fun[:-2] * SIG_OC)**2)) * 86400,
               rj.x[2], rj.x[3], np.degrees(rj.x[4]), rj.x[5], rj.x[6] * 86400, rj.x[0]))
        print("   delta %.3fd  dipres %.4fd" % (rj.x[9], rj.fun[-1] * sd))
        out.append(rj)
    np.save(TEAM / "dm_sge_outerfit3_clock.npy", rc.x)
    np.save(TEAM / "dm_sge_outerfit3_joint.npy", out[2].x)
    return out


if __name__ == "__main__":
    main()
