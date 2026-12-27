"""Job 72-ds3-a: empirical fake-outer-orbit test on the same TESS times.

The 100 fakes are the outer SB1 orbits of 100 other Gaia DR4 stars.  We evaluate
their periods and their normalized eccentric LTTE shapes at the TESS times.
For comparison, the real target has P=34.87146 d.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one"
# constants copied from to_clock_test (P_ORB, T0)
T0 = 3000.0
GAIA_P_ORB = 0.37422031595613
P_OUT = 34.87145975470243
E_OUT = 0.2402511252494294
TP_BTJD = 925.829239442842
OMEGA_OUT = np.radians(328.74852303890174)

# Saved phase-data and scan coefficients
ph = np.load(TEAM / "tight_one_phase_data.npz")
T = ph["t"]; Y = ph["y"]; W = ph["w"]; SEC = ph["sec"]; PHI = ph["phi"]; DTF = ph["dtf"]
# Rebuild the null design (same as to_clock_scan): 8 harmonics + 5 sector constants
# + linearized drift.
def fourier_basis(phi, K=8):
    cols = []
    for k in range(1, K + 1):
        a = 2 * np.pi * k * phi
        cols += [np.cos(a), np.sin(a)]
    return np.column_stack(cols)
X0 = np.column_stack([fourier_basis(PHI), np.eye(5)[SEC], DTF * (T - T0) / (GAIA_P_ORB * 86400.0)])
X0w = X0 * W[:, None]
yw = Y * W
Q, R = np.linalg.qr(X0w, mode="reduced")
y_perp = yw - Q @ (Q.T @ yw)
rss0 = float(y_perp @ y_perp)
der = DTF / (GAIA_P_ORB * 86400.0)


def dchi2_clock(Pout):
    om = 2 * np.pi / Pout
    C = np.column_stack([der * np.sin(om * (T - T0)), der * np.cos(om * (T - T0))]) * W[:, None]
    Cp = C - Q @ (Q.T @ C)
    G = Cp.T @ Cp
    h = Cp.T @ y_perp
    beta = np.linalg.solve(G, h)
    return float(h @ beta), beta


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(30):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def ltte_shape(P, e, omega, tp, t):
    M = 2 * np.pi * (t - tp) / P
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    # normalized to the standard amplitude prefactor = 1 second
    return -(1 - e * e) * np.sin(nu + omega) / (1 + e * np.cos(nu))


def shape_dchi2(tau_shape):
    # A free scalar amplitude for this eccentric LTTE shape.
    col = (der * tau_shape) * W
    cp = col - Q @ (Q.T @ col)
    h = float(cp @ y_perp)
    den = float(cp @ cp)
    return h * h / den, h / den


if __name__ == "__main__":
    fake = pd.read_csv(D / "fake_nss100.csv")
    print("fake rows", len(fake), "cols", list(fake.columns), flush=True)
    ok = np.isfinite(fake["period"]) & (fake["period"] > 0)
    fake = fake[ok].copy()
    Pout = fake.period.to_numpy(float)
    e = fake.eccentricity.to_numpy(float)
    om = np.radians(fake.arg_periastron.to_numpy(float))
    tp = 936.875 + fake.t_periastron.to_numpy(float)
    # periods from other Gaia SB1 outer solutions
    dcf = np.array([dchi2_clock(P)[0] for P in Pout])
    # each at its own eccentric LTTE shape, normalized amplitude free
    dcs = []
    sc = []
    for i in range(len(fake)):
        shp = ltte_shape(Pout[i], e[i], om[i], tp[i], T)
        a, b = shape_dchi2(shp)
        dcs.append(a); sc.append(b)
    dcs = np.array(dcs); sc = np.array(sc)
    # the actual target's shape
    real_shape = ltte_shape(P_OUT, E_OUT, OMEGA_OUT, TP_BTJD, T)
    real_shape_d, real_scale = shape_dchi2(real_shape)
    real_free_d, real_beta = dchi2_clock(P_OUT)
    print("real free", real_free_d, "beta", real_beta, "amp", np.hypot(*real_beta))
    print("real fixed-shape (LTTE normalized)", real_shape_d, "scale", real_scale)
    print("fakes free periods: min/median/max", np.min(dcf), np.median(dcf), np.max(dcf))
    print("fakes free > real", int(np.sum(dcf >= real_free_d)), "of", len(dcf),
          "percentile", 100 * np.mean(dcf < real_free_d))
    print("fakes shape dchi2: min/median/max", np.min(dcs), np.median(dcs), np.max(dcs))
    print("fake shapes > real fixed shape", int(np.sum(dcs >= real_shape_d)), "of", len(dcs),
          "percentile", 100 * np.mean(dcs < real_shape_d))
    print("fake shapes > 9", int(np.sum(dcs > 9)), "of", len(dcs))
    print("fake periods < 40:", int(np.sum(Pout < 40)), "P range", Pout.min(), Pout.max())
    out = fake[["source_id", "period", "eccentricity", "arg_periastron", "t_periastron"]].copy()
    out["dchi2_free"] = dcf
    out["dchi2_shape"] = dcs
    out["shape_scale_sec"] = sc
    out.to_csv(D / "fake_test_100.csv", index=False)
    summary = dict(n=len(fake), real_P=P_OUT, real_free_dchi2=float(real_free_d),
                   real_free_amp_s=float(np.hypot(*real_beta)),
                   real_shape_dchi2=float(real_shape_d), real_shape_scale=float(real_scale),
                   fake_free_median=float(np.median(dcf)), fake_free_rank=int(np.sum(dcf >= real_free_d)),
                   fake_shape_median=float(np.median(dcs)), fake_shape_rank=int(np.sum(dcs >= real_shape_d)),
                   fake_shape_gt9=int(np.sum(dcs > 9)))
    pd.DataFrame([summary]).to_csv(D / "fake_test_summary.csv", index=False)
    print(summary)
