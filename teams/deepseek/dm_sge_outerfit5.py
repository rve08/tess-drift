"""62-ds-a: outer orbit from own clock + the two geometric conjunction times from the dips,
with Gaia DR4 prior.  (No free geometric offset any more.)"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import dm_sge_outerfit3 as O
import dm_sge_outerfit4 as P4

TEAM = pathlib.Path(__file__).resolve().parent
TC54, TC81 = 2790.7347, 3525.8420
SIG_TC = 0.02


def resid5(q, with_tc=True, sig_tc=SIG_TC):
    r = O.resid(q[:10], False)              # clock only part
    # O.resid(q,False) expects 10 params [Pin,T0,Pout,e,om,Tp,Amp,cp,cs,delta];
    # with_dips=False ignores delta; q[:10] works.
    r = np.r_[r, P4.prior_res(q[:10])]
    if with_tc:
        Pout, e, om, Tp = q[2], q[3], q[4], q[5]
        t54 = O.conj_closest(Pout, e, om, Tp, TC54)
        t81 = O.conj_closest(Pout, e, om, Tp, TC81)
        r = np.r_[r, (t54 - TC54) / sig_tc, (t81 - TC81) / sig_tc]
    return r


def main():
    x0 = np.load(TEAM / "dm_sge_outerfit4_best.npy")
    x0 = np.r_[x0[:9], 0.0]
    lo, hi = O.LO, O.HI
    rc = least_squares(lambda q: resid5(q, True), x0, bounds=(lo, hi), x_scale="jac",
                       max_nfev=1500)
    chi = np.sum(rc.fun**2)
    print("JOINT clock+geomdips+Gaia prior chi2 %.2f" % chi)
    print("Pout %.4f e %.4f om %.2f Tp %.2f Amp %.1fs Pin %.8f T0 %.6f cp %.1fs cs %.1fs" %
          (rc.x[2], rc.x[3], np.degrees(rc.x[4]), rc.x[5], rc.x[6] * 86400,
           rc.x[0], rc.x[1], rc.x[7] * 86400, rc.x[8] * 86400))
    print("tc residuals (d):", rc.fun[-2:] * SIG_TC, "prior chi2", np.sum(P4.prior_res(rc.x[:10])**2),
          "clock chi2", np.sum(O.resid(rc.x[:10], False)**2))
    np.save(TEAM / "dm_sge_outerfit5_best.npy", rc.x)
    # profile P with two starts
    idx = [0, 1, 3, 4, 5, 6, 7, 8, 9]
    lo9 = np.array(lo)[idx]; hi9 = np.array(hi)[idx]
    rows = []
    prev = rc.x.copy()
    for P in np.arange(132.5, 134.501, 0.02):
        best = None
        for starter in [rc.x, prev]:
            v0 = np.clip(starter[idx], lo9 + 1e-9, hi9 - 1e-9)

            def rr(v):
                q = np.empty(10); q[idx] = v; q[2] = P
                return resid5(q, True)

            r = least_squares(rr, v0, bounds=(lo9, hi9), x_scale="jac", max_nfev=600)
            q = np.empty(10); q[idx] = r.x; q[2] = P
            c2 = np.sum(r.fun**2)
            if best is None or c2 < best[0]:
                best = (c2, q)
        c2, q = best
        rows.append(dict(P=P, chi2=c2, e=q[3], om_deg=np.degrees(q[4]), Tp=q[5],
                         Amp_s=q[6]*86400, clock_chi2=np.sum(O.resid(q, False)**2),
                         prior_chi2=np.sum(P4.prior_res(q)**2)))
        prev = q.copy()
        if abs(P * 5 - round(P * 5)) < 1e-6:
            print("  P %.3f chi2 %.1f e %.3f om %.1f Tp %.1f amp %.1f" %
                  (P, c2, q[3], np.degrees(q[4]), q[5], q[6]*86400), flush=True)
    prof = pd.DataFrame(rows)
    prof.to_csv(TEAM / "dm_sge_profileP_v5.csv", index=False)
    imin = prof.chi2.idxmin()
    print("BEST P %.4f chi2 %.2f" % (prof.P.iloc[imin], prof.chi2.iloc[imin]))
    print("1sigma P (dchi2<1):", prof.loc[prof.chi2 < prof.chi2.min() + 1, "P"].min(),
          prof.loc[prof.chi2 < prof.chi2.min() + 1, "P"].max())
    print(prof[["P", "chi2", "e", "om_deg", "Tp", "Amp_s", "prior_chi2"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
