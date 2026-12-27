"""Fit Gaia DR4 lap shapes to the four-star eclipse O-C and print diagnostics."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent

MORE = pd.read_csv(TEAM.parent / "claude" / "chat4" / "more_laps.csv")
# the TIC of the row at ra=313.72705, dec=39.84868 is 195335089
MORE.loc[(MORE.tic.isna()) & (abs(MORE.ra - 313.72705) < 0.001), "tic"] = 195335089
MORE.tic = MORE.tic.astype("Int64")

PAIR_PERIODS = {
    470026602: dict(A=1.771909, B=1.4224822),
    306768262: dict(A=2.611112, B=1.7289645),
    11479549: dict(A=2.753438, B=2.8234774),
    195335089: dict(A=1.134705, B=0.67895),
}


def anomaly(t, P, e, tp):
    l = (2 * np.pi * (t - tp) / P) % (2 * np.pi)
    E = l.copy()
    for _ in range(60):
        dE = (E - e * np.sin(E) - l) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-14:
            break
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return v, l


def shapes(t, P, e, omega, tp):
    v, l = anomaly(t, P, e, tp)
    G = (1 - e * e) * np.sin(v + omega) / (1 + e * np.cos(v)) + e * np.sin(omega)
    M = v - l + e * np.sin(v)
    return G, M


def design(t, typ, n, P, G, M, include_M=True, with_sd=True):
    cols = [np.ones_like(t), typ, n]
    if with_sd:
        cols.append(G)
        if include_M:
            cols.append(M)
    return np.array(cols).T


def fit(t, typ, n, sig, P, G, M, include_M=True, with_sd=True):
    X = design(t, typ, n, P, G, M, include_M, with_sd)
    q, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
    r = (t - X @ q) * 86400
    cov = np.linalg.inv((X / sig[:, None]).T @ (X / sig[:, None]))
    return q, r, np.sum((r / sig) ** 2), cov


if __name__ == "__main__":
    for tic in PAIR_PERIODS:
        row = MORE[MORE.tic == tic].iloc[0]
        Pout = row.P_out_d
        perr = row.P_out_err
        e = row.e
        tp = row.t_peri_btjd_tcb
        om = np.radians(row.omega_deg)
        print("\n================ TIC", tic, "Pout %.3f+-%.3f e %.4f tp %.1f omega %.2f"
              % (Pout, perr, e, tp, np.degrees(om)))
        for pair in ("A", "B"):
            d = pd.read_csv(TEAM / f"four_{tic}_{pair}_times.csv").sort_values("sector")
            # cycle numbers must be continuous across types; use the stored primary nrep
            p = d[["t_p", "nrep", "p_err"]].copy()
            p["typ"] = 0.0
            p = p.rename(columns={"t_p": "t", "p_err": "err"})
            s = d[["t_s", "nrep", "s_err"]].copy()
            s["typ"] = 1.0
            s = s.rename(columns={"t_s": "t", "s_err": "err"})
            q = pd.concat([p, s], ignore_index=True)
            t = q.t.to_numpy()
            typ = q.typ.to_numpy()
            n = q.nrep.to_numpy(float)
            sig = q.err.to_numpy() * PAIR_PERIODS[tic][pair] * 86400
            sig = np.maximum(sig, 5.0)
            G, M = shapes(t, Pout, e, om, tp)
            include_M = PAIR_PERIODS[tic][pair] ** 2 / (2 * np.pi * Pout) * 86400 > 30
            q0, r0, chi0, cov0 = fit(t, typ, n, sig, PAIR_PERIODS[tic][pair], G, M,
                                     include_M=include_M, with_sd=False)
            q1, r1, chi1, cov1 = fit(t, typ, n, sig, PAIR_PERIODS[tic][pair], G, M,
                                     include_M=include_M, with_sd=True)
            kpar = 3 if include_M else 2
            s = q1[3] * 86400
            dval = q1[4] * 86400 if include_M else np.nan
            es = np.sqrt(cov1[3, 3]) * 86400
            ed = np.sqrt(cov1[4, 4]) * 86400 if include_M else np.nan
            print(" Pair", pair, "n", len(t), "includeM", include_M,
                  "chi2 lin %.1f -> model %.1f (dof %d)" % (chi0, chi1, len(t) - 3 - kpar),
                  "s = %.1f +- %.1f s  d = %s" %
                  (s, es, ("%.1f +- %.1f s" % (dval, ed)) if include_M else "--"))
            print("   Pfit lin %.9f ; model s,d q=%s" %
                  (q0[2], np.round(q1[3:], 5)))
            print("   residuals lin p/s chi2", chi0)
