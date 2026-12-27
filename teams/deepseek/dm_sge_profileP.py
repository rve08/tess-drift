"""62-ds-a: profile the outer period (clock + dips), and check flat sectors."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import dm_sge_outerfit3 as O

TEAM = O.__dict__["TEAM"] if "TEAM" in O.__dict__ else __import__("pathlib").Path(__file__).resolve().parent
SEC = {14: (1683.4, 1710.2), 40: (2390.7, 2418.9), 54: (2769.9, 2796.1),
       80: (3479.9, 3506.3), 81: (3506.6, 3533.2)}


def fit_at(Pout, x0=None):
    if x0 is None:
        x0 = np.load(TEAM / "dm_sge_outerfit3_joint.npy")
    # free params: [Pin,T0, e,om,Tp,Amp,cp,cs,delta] (indexes excluding Pout=2)
    idx = [0, 1, 3, 4, 5, 6, 7, 8, 9]
    lo = np.array(O.LO)[idx]; hi = np.array(O.HI)[idx]
    q0 = np.clip(np.array(x0)[idx], lo + 1e-9, hi - 1e-9)

    def resid(v):
        q = np.empty(10)
        q[idx] = v; q[2] = Pout
        return O.resid(q, True, O.SIG_DIP)

    r = least_squares(resid, q0, bounds=(lo, hi), x_scale="jac", max_nfev=600)
    q = np.empty(10); q[idx] = r.x; q[2] = Pout
    return q, np.sum(r.fun**2)


def conjunctions(Pout, e, om, Tp, tmin=1600, tmax=3600, step=0.05):
    t = np.arange(tmin, tmax, step)
    nu, _ = O.orbit(t, Pout, e, om, Tp)
    c = np.cos(nu + om)
    idx = np.where(np.sign(c[1:]) != np.sign(c[:-1]))[0]
    out = []
    for i in idx:
        out.append(t[i] + (t[i + 1] - t[i]) * (-c[i]) / (c[i + 1] - c[i]))
    return np.array(out)


def main():
    x0 = np.load(TEAM / "dm_sge_outerfit3_joint.npy")
    rows = []
    for P in np.arange(132.50, 134.501, 0.05):
        q, chi = fit_at(P, x0)
        ts = conjunctions(P, q[3], q[4], q[5])
        inside = {s: bool(np.any((ts > a) & (ts < b))) for s, (a, b) in SEC.items()}
        row = dict(P=P, chi2=chi, Pin=q[0], e=q[3], om_deg=np.degrees(q[4]), Tp=q[5],
                   Amp_s=q[6] * 86400, delta=q[9], **{f"inside_s{s}": inside[s] for s in SEC})
        rows.append(row)
        print("P %.2f chi2 %.1f e %.3f om %.1f Tp %.1f  inside:" % (P, chi, q[3], np.degrees(q[4]), q[5]),
              " ".join(f"s{s}={'Y' if inside[s] else 'n'}" for s in SEC), flush=True)
        x0 = np.r_[q[:6], q[6:]]  # keep solution as next start (same layout)
        x0 = q.copy()
    pd.DataFrame(rows).to_csv(TEAM / "dm_sge_profileP.csv", index=False)


if __name__ == "__main__":
    main()
