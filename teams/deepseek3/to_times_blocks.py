"""Job 72-ds3-a: own 0.5-day-block minimum-time series (O-C in seconds).

The TESS light curve is a continuous double wave; a 0.5 d block contains
2.67 cycles at 0.18711 d.  Within each block I fit the global Fourier shape
T(phi) plus derivative D(phi), c + a*T + b*D.  b/a is the phase offset in
orbital cycles, hence tau = (b/a)/f_orb in seconds.  The linear nuisance
period drift is already in phi from the global null fit.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
z = np.load(TEAM / "tight_one_phase_data.npz")
T = z["t"]; Y = z["y"]; W = z["w"]; SEC = z["sec"]; PHI = z["phi"]; TF = z["tf"]; DTF = z["dtf"]
FREQ = 2.672222638273948
BLOCK = 0.5
SECTORS = [8, 34, 61, 88, 99]


def fit_block(mask):
    phi = PHI[mask]; y = Y[mask]; w = W[mask]
    t = T[mask]
    X = np.column_stack([np.ones(mask.sum()), TF[mask], DTF[mask]])
    Xw = X * w[:, None]
    coef, *_ = np.linalg.lstsq(Xw, y * w, rcond=None)
    r = (y - X @ coef) * w
    dof = mask.sum() - 3
    s2 = float(r @ r / max(1, dof))
    cov = np.linalg.pinv(Xw.T @ Xw) * s2
    a, b = coef[1], coef[2]
    tau_day = (b / a) / FREQ
    # error of ratio b/a
    if a != 0:
        var_ratio = (cov[2, 2] * a * a + b * b * cov[1, 1] - 2 * a * b * cov[1, 2]) / a**4
        tau_err = np.sqrt(max(var_ratio, 0.0)) / FREQ * 86400.0
    else:
        tau_err = np.nan
    return float(t.mean()), float(tau_day * 86400), float(tau_err), int(mask.sum()), float(a), float(np.sqrt(s2))


rows = []
for si, sec in enumerate(SECTORS):
    m = SEC == si
    t = T[m]
    start = t.min()
    stop = t.max()
    nblock = int(np.ceil((stop - start) / BLOCK))
    for k in range(nblock):
        a = start + k * BLOCK
        b = min(start + (k + 1) * BLOCK, stop)
        mm = m & (T >= a) & (T < b)
        if mm.sum() < 20:
            continue
        tm, tau, err, n, amp, rms = fit_block(mm)
        rows.append(dict(sector=sec, block=k, t_start=a, t_stop=b, t_mean=tm,
                         n=n, shift_s=tau, shift_err_s=err,
                         amplitude_scale=amp, rms=rms))
        print(sec, k, "n", n, "t", round(tm, 3), "shift_s", round(tau, 1),
              "err", round(err, 1), "amp", round(amp, 3), "rms", round(rms, 4), flush=True)

df = pd.DataFrame(rows)
df.to_csv(TEAM / "tight_one_oc_blocks.csv", index=False)
print("rows", len(df))
# A quick weighted sinusoid at 34.87146 on these blocks, and per-sector means.
P = 34.87145975470243
x = np.sin(2 * np.pi * (df.t_mean.values - 3000.0) / P)
c = np.cos(2 * np.pi * (df.t_mean.values - 3000.0) / P)
s = df.shift_err_s.values
ok = np.isfinite(s) & (s > 0)
X = np.column_stack([np.ones(ok.sum()), x[ok], c[ok]])
co = np.linalg.lstsq(X / s[ok, None], df.shift_s.values[ok] / s[ok], rcond=None)[0]
resid = (df.shift_s.values[ok] - X @ co) / s[ok]
chi2 = float(resid @ resid)
print("block fit at 34.87: A,B,const", co, "chi2", chi2, "n", ok.sum())
print("block mean by sector")
print(df.groupby("sector")[["shift_s", "shift_err_s"]].agg(["mean", "median", "count"]).to_string())
