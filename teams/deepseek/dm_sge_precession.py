"""62-ds-a: does slow apsidal turning of the outer orbit remove the weak points?"""
from __future__ import annotations

import pathlib

import numpy as np
from scipy.optimize import least_squares

import dm_sge_outerfit3 as O
import dm_sge_outerfit4 as P4
import dm_sge_outerfit5 as O5

TEAM = pathlib.Path(__file__).resolve().parent
TREF = 936.875  # Gaia ref_epoch 2017.5 in BTJD


def prec_orbit(t, P, e, om0, Tp, wdot):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = (1 - e * e) / (1 + e * np.cos(nu))
    omt = om0 + wdot * (t - TREF)
    return nu, r, omt


def zshape_prec(t, P, e, om0, Tp, wdot):
    nu, r, omt = prec_orbit(t, P, e, om0, Tp, wdot)
    return r * np.sin(nu + omt)


def conj_prec(P, e, om0, Tp, wdot, target):
    def f(t):
        nu, r, omt = prec_orbit(np.array([t]), P, e, om0, Tp, wdot)
        return np.cos(nu[0] + omt[0])
    t = target
    for _ in range(30):
        h = 1e-4
        f0 = f(t)
        df = (f(t + h) - f(t - h)) / (2 * h)
        if abs(df) < 1e-12:
            break
        dt = f0 / df
        t -= dt
        if abs(dt) < 1e-10:
            break
    return t


def resid_pre(q, with_tc=True, sig_tc=0.02):
    Pin, T0, Pout, e, om0, Tp, Amp, cp, cs, wdot = q
    zz = zshape_prec(O.tobs, Pout, e, om0, Tp, wdot)
    r = O.tobs - (T0 + Pin * O.x + np.where(O.isp, cp, cs) + Amp * zz)
    out = [r / O.SIG_OC]
    out.append(P4.prior_res(q[:9]))  # uses q[2],q[5],q[3],q[4] -> (P,Tp,e,omega0)
    if with_tc:
        t54 = conj_prec(Pout, e, om0, Tp, wdot, O5.TC54)
        t81 = conj_prec(Pout, e, om0, Tp, wdot, O5.TC81)
        out.append(np.array([(t54 - O5.TC54) / sig_tc, (t81 - O5.TC81) / sig_tc]))
    return np.concatenate(out)


def main():
    q5 = np.load(TEAM / "dm_sge_outerfit5_best.npy")[:9]
    p0 = np.r_[q5, 0.0]   # wdot = 0 start
    lo = np.r_[O.LO[:9], -5e-4]; hi = np.r_[O.HI[:9], 5e-4]
    r = least_squares(lambda q: resid_pre(q, True), p0, bounds=(lo, hi), x_scale="jac",
                      max_nfev=1000)
    chi = np.sum(r.fun**2)
    q = r.x
    print("PRECESSION FIT (free wdot): chi2 %.1f  P %.4f e %.4f om0 %.2f Tp %.2f "
          "Amp %.1fs Pin %.8f wdot %.4g rad/d (%.3f deg/yr)" %
          (chi, q[2], q[3], np.degrees(q[4]), q[5], q[6] * 86400, q[0],
           q[9], np.degrees(q[9]) * 365.25))
    zz = zshape_prec(O.tobs, q[2], q[3], q[4], q[5], q[9])
    clock_r = (O.tobs - (q[1] + q[0] * O.x + np.where(O.isp, q[7], q[8]) + q[6] * zz)) / O.SIG_OC
    print("  prior chi2 %.2f  clock chi2 %.1f  tc res %.4f %.4f" %
          (np.sum(P4.prior_res(q[:9])**2), np.sum(clock_r**2),
           r.fun[-2] * 0.02, r.fun[-1] * 0.02))
    # predicted quadrupole rate
    P, e, om0, Tp = q[2], q[3], q[4], q[5]
    a_in = (3.784 * (2.77532349 / 365.25)**2)**(1 / 3) * 215.032
    Mtot = 3.784 + 1.0
    a_out = (Mtot * (P / 365.25)**2)**(1 / 3) * 215.032
    wdot_pred = 0.75 * (2 * np.pi / P) * (a_in / a_out)**2 * (2.088 * 1.696 / 3.784**2) / (1 - e**2)**2
    print("quadrupole prediction wdot %.4g rad/d = %.3f deg/yr" %
          (wdot_pred, np.degrees(wdot_pred) * 365.25))
    # Fit with wdot FIXED to the quadrupole value
    r2 = least_squares(lambda q: resid_pre(q, True), np.r_[q5, wdot_pred],
                       bounds=(lo, hi), x_scale="jac", max_nfev=1000)
    print("PREDICTED-PREC fit: chi2 %.1f P %.4f e %.4f om0 %.2f Tp %.2f Amp %.1fs" %
          (np.sum(r2.fun**2), r2.x[2], r2.x[3], np.degrees(r2.x[4]), r2.x[5], r2.x[6] * 86400))
    # No-precession fit chi2 from outerfit5 best
    print("no-precession chi2 (outerfit5):", np.sum(O5.resid5(np.r_[q5, 0.0], True)**2))
    np.save(TEAM / "dm_sge_precession_fit.npy", q)
    np.save(TEAM / "dm_sge_precession_fixed.npy", r2.x)


if __name__ == "__main__":
    main()
