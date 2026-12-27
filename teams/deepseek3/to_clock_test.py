"""Job 72-ds3-a: test the TESS photometric clock for the 34.87 d outer orbit.

This script works on the full light curve rather than on precomputed eclipse
times: it fits a global Fourier template at the orbital frequency, with the
phase allowed to vary slowly as a sinusoid at the candidate outer period.
All units in the phase model are seconds of time delay.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one"
GAIA = D
V = pd.read_csv(GAIA / "vari_eclipsing_binary.csv").iloc[0]
FREQ = float(V.frequency)              # cycles/day, full orbital frequency
P_ORB = 1.0 / FREQ
# Gaia DR4 SB1 row for the outer orbit (we only use the lap/eccentric RV solution)
NSS = pd.read_csv(GAIA / "nss_two_body_orbit.csv")
NSS_SB = NSS[NSS.solution_type == "SB1"].iloc[0]
P_OUT = float(NSS_SB.period)
E_OUT = float(NSS_SB.eccentricity)
TP_BTJD = 936.875 + float(NSS_SB.t_periastron)
OMEGA_OUT = np.radians(float(NSS_SB.arg_periastron))
K_OUT = float(NSS_SB.semi_amplitude_primary)
SECTIONS = [8, 34, 61, 88, 99]
K_HARM = 8
T0 = 3000.0

# load data, normalize and use robust clipping; the noise is measured per sector
raw = {}
for s in SECTIONS:
    z = np.load(D / "own" / f"own_s{s:04d}.npz")
    q = np.asarray(z["q"]).astype(int)
    t = np.asarray(z["t"], float)
    y = np.asarray(z["flux_r2.5"], float)
    good = (q == 0) & np.isfinite(t) & np.isfinite(y)
    t = t[good]
    y = y[good]
    y = y / np.median(y) - 1.0
    # robust clipping: reject gross outliers from the edge/quality flags
    med = np.median(y)
    mad = 1.4826 * np.median(np.abs(y - med))
    keep = np.abs(y - med) < 7.0 * mad
    raw[s] = dict(t=t[keep], y=y[keep])
    print(s, "n", len(t), "kept", keep.sum(), "medabs", mad, flush=True)

# A preliminary per-sector Fourier fit gives the per-sector RMS used as weights.
def fourier_design(phase_cycles, nh=K_HARM):
    cols = []
    for k in range(1, nh + 1):
        a = 2 * np.pi * k * phase_cycles
        cols.extend([np.cos(a), np.sin(a)])
    return np.column_stack(cols)

# Build the template with no clock and a free linear frequency drift; use
# sector constants.  This is the null model for the clock search.
def build_and_fit_null():
    parts = []
    for s in SECTIONS:
        parts.append((s, raw[s]["t"] - T0, raw[s]["y"]))
    # initial unweighted template fit with per-sector constant
    allt = np.concatenate([p[1] for p in parts])
    ally = np.concatenate([p[2] for p in parts])
    sec = np.concatenate([np.full(len(p[1]), i) for i, p in enumerate(parts)])
    ph = FREQ * allt
    Xf = fourier_design(ph)
    Xc = np.zeros((len(allt), len(SECTIONS)))
    Xc[np.arange(len(allt)), sec] = 1.0
    X = np.column_stack([Xf, Xc])
    coef = np.linalg.lstsq(X, ally, rcond=None)[0]
    res = ally - X @ coef
    sig = []
    for i, s in enumerate(SECTIONS):
        rs = res[sec == i]
        sig.append(float(np.std(rs, ddof=1)))
    return np.array(sig), coef


SIG = build_and_fit_null()[0]
print("noise per sector", dict(zip(SECTIONS, SIG)), flush=True)


def data_arrays():
    t = np.concatenate([raw[s]["t"] for s in SECTIONS])
    y = np.concatenate([raw[s]["y"] for s in SECTIONS])
    w = np.concatenate([np.full(len(raw[s]["t"]), 1.0 / SIG[i]) for i, s in enumerate(SECTIONS)])
    sec = np.concatenate([np.full(len(raw[s]["t"]), i) for i, s in enumerate(SECTIONS)])
    return t, y, w, sec


T, Y, W, ISEC = data_arrays()
NS = len(SECTIONS)


def design_for_phase(phase_cycles, sec, K=K_HARM):
    """Template Fourier terms + per-sector constants. phase in cycles."""
    cols = []
    for k in range(1, K + 1):
        a = 2 * np.pi * k * phase_cycles
        cols.extend([np.cos(a), np.sin(a)])
    X = np.column_stack(cols + [np.eye(NS)[sec]].T if False else cols)
    X = np.column_stack([X, np.eye(NS)[sec]])
    return X


def fit_varpro(params, mode="alt", Pout=None, t0=T0, K=K_HARM):
    """Variable projection residual.

    params for alt: tau_sin [s], tau_cos [s], drift [s/day]
    params for null: drift [s/day]
    Delay model: tau(t)= A sin(wt)+B cos(wt)+drift*(t-t0)
    """
    if mode == "alt":
        A, B, drift = params
        om = 2 * np.pi / Pout
        tau = A * np.sin(om * (T - t0)) + B * np.cos(om * (T - t0)) + drift * (T - t0)
    elif mode == "null":
        drift = params[0]
        tau = drift * (T - t0)
    elif mode == "zero":
        tau = np.zeros_like(T)
    phase = FREQ * (T - t0) + tau / (P_ORB * 86400.0)
    X = design_for_phase(phase, ISEC, K=K)
    # weighted linear least squares
    Xw = X * W[:, None]
    yw = Y * W
    coef, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    r = (Y - X @ coef) * W
    return r, coef, phase, tau


def chi2_of_resid(r):
    return float(r @ r)


def fit_case(mode, Pout=None, x0=None):
    if x0 is None:
        x0 = np.zeros(3 if mode == "alt" else 1)
    fun = lambda p: fit_varpro(p, mode=mode, Pout=Pout)[0]
    sol = least_squares(fun, x0, method="lm", x_scale="jac", max_nfev=300,
                        ftol=1e-12, xtol=1e-12, gtol=1e-12)
    r, coef, phase, tau = fit_varpro(sol.x, mode=mode, Pout=Pout)
    return dict(mode=mode, Pout=Pout, params=sol.x.tolist(), chi2=chi2_of_resid(r),
                rms=float(np.sqrt(np.mean((r / W) ** 2))), n=len(r),
                success=bool(sol.success), message=str(sol.message), nfev=int(sol.nfev),
                r=r, coef=coef, phase=phase, tau=tau)


if __name__ == "__main__":
    print("freq", FREQ, "P_orb", P_ORB, "Pout", P_OUT, "e", E_OUT,
          "tp", TP_BTJD, "omega", np.degrees(OMEGA_OUT), "K", K_OUT, flush=True)
    # null without a linear period drift
    z = fit_case("zero")
    print("ZERO", {k: z[k] for k in ("chi2", "rms", "n", "success", "nfev")}, flush=True)
    # null with a linear frequency drift
    null = fit_case("null")
    print("NULL", {k: null[k] for k in ("chi2", "rms", "n", "params", "success", "nfev")}, flush=True)
    # clock at the Gaia outer period
    alt = fit_case("alt", Pout=P_OUT)
    print("ALT", {k: alt[k] for k in ("chi2", "rms", "n", "params", "success", "nfev")}, flush=True)
    print("dchi2 alt-null", null["chi2"] - alt["chi2"], flush=True)
    print("tau amplitude (s)", np.hypot(alt["params"][0], alt["params"][1]), flush=True)
    np.savez(TEAM / "tight_one_clock_fit_gaia.npz", t=T, y=Y, w=W, sec=ISEC,
             r_null=null["r"], r_alt=alt["r"], tau=alt["tau"], phase=alt["phase"],
             params=np.array(alt["params"]), chi2_null=null["chi2"], chi2_alt=alt["chi2"])
    # save residual chi2 decomposition per sector
    for i, s in enumerate(SECTIONS):
        m = ISEC == i
        print("sector", s, "n", int(m.sum()), "chi2_null", float(null["r"][m] @ null["r"][m]),
              "chi2_alt", float(alt["r"][m] @ alt["r"][m]), flush=True)
