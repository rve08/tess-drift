"""Job 72-ds3-a: per-sector free clock search and the 34.87 d fit."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
ph = np.load(TEAM / "tight_one_phase_data.npz")
T = ph["t"]; Y = ph["y"]; W = ph["w"]; SEC = ph["sec"]; PHI = ph["phi"]; DTF = ph["dtf"]
P_ORB = 0.37422031595613
T0 = 3000.0
P_OUT = 34.87145975470243
SECTORS = [8, 34, 61, 88, 99]


def fb(phi, K=8):
    cols = []
    for k in range(1, K + 1):
        a = 2 * np.pi * k * phi
        cols += [np.cos(a), np.sin(a)]
    return np.column_stack(cols)


def one(si, Pout):
    m = SEC == si
    t = T[m]; y = Y[m]; w = W[m]; phi = PHI[m]; dtf = DTF[m]
    X0 = np.column_stack([fb(phi), np.ones(m.sum()), dtf * (t - T0) / (P_ORB * 86400.0)])
    q, _ = np.linalg.qr(X0 * w[:, None], mode="reduced")
    yw = y * w
    yperp = yw - q @ (q.T @ yw)
    deriv = dtf / (P_ORB * 86400.0)
    om = 2 * np.pi / Pout
    C = np.column_stack([deriv * np.sin(om * (t - T0)), deriv * np.cos(om * (t - T0))]) * w[:, None]
    cp = C - q @ (q.T @ C)
    G = cp.T @ cp; h = cp.T @ yperp
    beta = np.linalg.solve(G, h)
    return float(h @ beta), beta, len(y)


if __name__ == "__main__":
    rows = []
    Pgrid = np.geomspace(10.0, 60.0, 4000)
    for si, sec in enumerate(SECTORS):
        d, beta, n = one(si, P_OUT)
        vals = np.array([one(si, P)[0] for P in Pgrid])
        j = int(np.nanargmax(vals))
        rows.append(dict(sector=sec, n=n, dchi2_3487=float(d), A_s=float(beta[0]),
                         B_s=float(beta[1]), amp_s=float(np.hypot(*beta)),
                         best_P=float(Pgrid[j]), best_dchi2=float(vals[j])))
        print(sec, rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(TEAM / "tight_one_clock_by_sector.csv", index=False)
