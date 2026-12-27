import sys
sys.path.insert(0, "teams/deepseek2")
import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear
import four_fit_gaia as fg
import seven_data as sd

Q = sd.QUAD.copy()
Q["tic"] = Q.tic.astype(str).str.replace(".0", "", regex=False)
DATA = {}
for tic in sd.TICS:
    row = Q[Q.tic == tic].iloc[0]
    for pair in ("A", "B"):
        d = pd.read_csv(f"teams/deepseek2/seven_{tic}_times.csv")
        d = d[d.pair == pair].sort_values("sector")
        Ppair = row.pair_A_d if pair == "A" else row.pair_B_d
        if len(d) == 0:
            continue
        if np.isfinite(d.t_s).all() and d.s_err.notna().all():
            t = np.r_[d.t_p, d.t_s]
            n = np.r_[d.nrep, d.nrep].astype(float)
            typ = np.r_[np.zeros(len(d)), np.ones(len(d))]
            sig = np.maximum(np.r_[d.p_err, d.s_err] * Ppair * 86400, 5.0)
            X0 = np.c_[np.ones_like(t), typ, n, typ * n]
        else:
            t = d.t_p.to_numpy()
            n = d.nrep.to_numpy(float)
            sig = np.maximum(d.p_err.to_numpy() * Ppair * 86400, 5.0)
            X0 = np.c_[np.ones_like(t), n]
        DATA[(tic, pair)] = (t, sig, X0, Ppair)


def one(tic, pair, Pn, en, omn, tpn):
    t, sig, X0, Ppair = DATA[(tic, pair)]
    G, M = fg.shapes(t, Pn, en, omn, tpn)
    include = Ppair * Ppair / (2 * np.pi * Pn) * 86400 > 30
    X = np.c_[X0, G] if not include else np.c_[X0, G, M]
    q0 = np.linalg.lstsq(X0 / sig[:, None], t / sig, rcond=None)[0]
    c0 = np.sum(((t - X0 @ q0) * 86400 / sig) ** 2)
    A = X / sig[:, None]
    y = t / sig
    lb = np.full(X.shape[1], -np.inf)
    ub = np.full(X.shape[1], np.inf)
    if include:
        lb[-1] = 0
    q1 = lsq_linear(A, y, bounds=(lb, ub), tol=1e-12, lsmr_tol="auto").x
    c1 = np.sum(((t - X @ q1) * 86400 / sig) ** 2)
    return c0 - c1, (q1[-2] if include else q1[-1])


def valid(tic, Pn, en, omn, tpn):
    (gA, sA), (gB, sB) = one(tic, "A", Pn, en, omn, tpn), one(tic, "B", Pn, en, omn, tpn)
    return gA + gB if sA * sB < 0 else max(gA, gB), (gA, sA, gB, sB)


if __name__ == "__main__":
    rng = np.random.default_rng(1707)
    for tic in sd.TICS:
        row = Q[Q.tic == tic].iloc[0]
        P, e, tp, om = row.P_out_d, row.e, row.t_peri_btjd_tcb, np.radians(row.omega_deg)
        actual, det = valid(tic, P, e, om, tp)
        vals = []
        for k in range(300):
            Pn = 100 + 1400 * rng.random()
            tpn = Pn * rng.random()
            vals.append(valid(tic, Pn, e, om, tpn)[0])
        vals = np.array(vals)
        print("%s actual %.0f p_exceed %.3f p95 %.0f median %.0f | gA %.0f sA %.0f gB %.0f sB %.0f" %
              (tic, actual, np.mean(vals >= actual), np.percentile(vals, 95),
               np.median(vals), det[0], det[1], det[2], det[3]), flush=True)
