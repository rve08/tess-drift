"""Fit Gaia DR4 epoch RVS velocities of TIC 158631654.

Model: v(t) = gamma + K_in sin(2 pi (t-t0)/P_in) + v_outer(t; astrometric orbit)
The inner period is 1.78704588 d (Gaia NSS EclipsingSpectroSB1). We fit K_in
and phase freely. Then we compare the residuals with the outer-orbit velocity
expected from the Gaia astrometric orbit of the photocenter (if the light is
the inner pair, its velocity is the derivative of the astrometric orbit).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
RVS = TEAM / "cache" / "gaia" / "EPOCH_PARAMETERS_RVS_SINGLE.csv"
P_IN = 1.7870458807155059

# astrometric outer orbit (NSS row 0)
P_OUT = 420.7989607671729
E_OUT = 0.15349181084416819
OMEGA_OUT = np.radians(62.631627205060695)
A0_MAS = 1.5913845197275338
PLX_MAS = 2.9295209288996
I_OUT = np.radians(75.99740349483943)
TP_OUT_2010 = 62.932911192718166
TP_OUT = TP_OUT_2010 - 1802.5  # BTJD; see epoch_astrometry.txt for tp convention
AU_KM = 149597870.7
DAY = 86400.0


def E_of_time(t, P, tp, e):
    M = (2 * np.pi * (t - tp) / P) % (2 * np.pi)
    E = M.copy()
    for _ in range(40):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    return E


def load():
    d = pd.read_csv(RVS)
    d = d[d["rv_validity_flag"].astype(str).str.lower() == "true"].copy()
    d = d[d["radial_velocity"].notna()]
    # obs_time_rv is in days since J2010.0 (same clock as Gaia t_periastron):
    # its maximum 3659.16 - 1802.5 = 1856.66 equals the latest epoch-astrometry time.
    d["t_btjd"] = d["obs_time_rv"] - 1802.5
    return d


def outer_v(t, P=P_OUT, e=E_OUT, tp=TP_OUT, omega=OMEGA_OUT, K=None):
    """Line-of-sight velocity of the visible pair due to the outer orbit (km/s)."""
    if K is None:
        K = 2 * np.pi * (A0_MAS / PLX_MAS) * AU_KM * np.sin(I_OUT) / (
            P * DAY * np.sqrt(1 - e * e)
        )
    E = E_of_time(t, P, tp, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return K * (np.cos(nu + omega) + e * np.cos(omega))


if __name__ == "__main__":
    d = load()
    t = d["t_btjd"].to_numpy(float)
    v = d["radial_velocity"].to_numpy(float)
    sig = d["radial_velocity_error"].to_numpy(float)
    print("N =", len(t), "time range", t.min(), t.max())
    print("rv range", v.min(), v.max(), "median err", np.median(sig))

    # fit the inner orbit: gamma + A cos(2pi(t-tref)/P)+B sin(...)
    tref = 2700.0
    def inner_X(t):
        ph = 2 * np.pi * (t - tref) / P_IN
        return np.c_[np.ones_like(t), np.cos(ph), np.sin(ph)]
    X = inner_X(t)
    q, *_ = np.linalg.lstsq(X / sig[:, None], v / sig, rcond=None)
    r = v - X @ q
    chi2 = np.sum((r / sig) ** 2)
    K_in = np.hypot(q[1], q[2])
    print("inner only: gamma=%.3f K_in=%.3f (Gaia NSS 87.502) chi2=%.2f dof=%d rms=%.2f"
          % (q[0], K_in, chi2, len(t) - 3, r.std()))

    # add the outer velocity from the astrometric orbit as a fixed-shape term with free amplitude
    vo = outer_v(t)
    print("predicted outer K from astrometry = %.3f km/s; range %.2f to %.2f"
          % (2 * np.pi * (A0_MAS / PLX_MAS) * AU_KM * np.sin(I_OUT) / (P_OUT * DAY * np.sqrt(1 - E_OUT ** 2)),
             vo.min(), vo.max()))
    for sign in (1, -1):
        Xo = np.c_[X, sign * vo]
        qo, *_ = np.linalg.lstsq(Xo / sig[:, None], v / sig, rcond=None)
        ro = v - Xo @ qo
        chi2o = np.sum((ro / sig) ** 2)
        print("with outer (sign %+d): gamma=%.2f K_in=%.3f outer_scale=%.3f chi2=%.2f rms=%.2f"
              % (sign, qo[0], np.hypot(qo[1], qo[2]), qo[3], chi2o, ro.std()))

    # allow the outer amplitude and phase to be free (sin & cos at P_out, e fixed)
    E = E_of_time(t, P_OUT, TP_OUT, E_OUT)
    nu = 2 * np.arctan2(np.sqrt(1 + E_OUT) * np.sin(E / 2), np.sqrt(1 - E_OUT) * np.cos(E / 2))
    Xout = np.c_[X, np.cos(nu + OMEGA_OUT), np.sin(nu + OMEGA_OUT)]
    qf, *_ = np.linalg.lstsq(Xout / sig[:, None], v / sig, rcond=None)
    rf = v - Xout @ qf
    print("free outer amplitude, fixed phase: chi2=%.2f rms=%.2f cos=%.2f sin=%.2f Kout=%.2f"
          % (np.sum((rf / sig) ** 2), rf.std(), qf[3], qf[4], np.hypot(qf[3], qf[4])))

    # joint non-linear fit of gamma, K_in, phase_in, K_out (with outer shape/phase fixed)
    def resid_joint(x):
        gamma, kin, ph, kout = x
        model = gamma + kin * np.cos(2 * np.pi * (t - tref) / P_IN + ph) + kout * vo / np.hypot(vo.max(), 1e-9)
        return (v - model) / sig
    # use vo normalized shape; K_out is then amplitude in km/s
    shape = vo / (np.max(vo) - np.min(vo)) * 2  # peak-to-peak 2 -> K_out is semi-amplitude
    def resid_joint2(x):
        gamma, kin, ph, kout = x
        model = gamma + kin * np.cos(2 * np.pi * (t - tref) / P_IN + ph) + kout * shape
        return (v - model) / sig
    res = least_squares(resid_joint2, [np.mean(v), 87.0, 0.0, 10.0], max_nfev=1000)
    print("joint: gamma=%.2f K_in=%.2f phase=%.3f K_out=%.2f chi2=%.2f"
          % (res.x[0], res.x[1], res.x[2], res.x[3], 2 * res.cost))
    print("       predicted K_out (astrometry) = %.2f km/s"
          % (2 * np.pi * (A0_MAS / PLX_MAS) * AU_KM * np.sin(I_OUT) / (P_OUT * DAY * np.sqrt(1 - E_OUT ** 2))))

    # save the per-visit table with model columns
    out = d.copy()
    out["inner_model"] = q[0] + q[1] * np.cos(2 * np.pi * (t - tref) / P_IN) + q[2] * np.sin(2 * np.pi * (t - tref) / P_IN)
    out["resid_inner"] = r
    out["outer_pred"] = vo
    out["resid_joint"] = v - (res.x[0] + res.x[1] * np.cos(2 * np.pi * (t - tref) / P_IN + res.x[2]) + res.x[3] * shape)
    out.to_csv(TEAM / "rvs_epoch_fit.csv", index=False)
