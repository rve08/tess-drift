"""Exploratory Gaia single-brightness eclipse-clock test (one star)."""
import pathlib
import sys

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
G = CACHE / "gaia"

tic = sys.argv[1] if len(sys.argv) > 1 else "390299306"
tgt = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str}).set_index("ID")
P = float(tgt.loc[tic, "P_in"])

d = pd.read_csv(G / f"{tic}_PHOTOMETRY.csv")
t = d.g_obs_time.to_numpy(float) - 1802.5
f = d.g_flux.to_numpy(float)
e = d.g_flux_error.to_numpy(float)
m = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
t, f, e = t[m], f[m], e[m]
med = np.median(f)
y = f / med - 1.0
s = e / med
print(tic, "N", len(t), "P", P, "sigma med", np.median(s), "yrange", y.min(), y.max())


def tmpl_fit(t, y, s, P, K):
    phi = t / P
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
    X = np.column_stack(cols)
    w = 1 / s
    co, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    r = (y - X @ co) / s
    return co, float(r @ r), X


best = None
for K in range(3, 13):
    co, chi2, X = tmpl_fit(t, y, s, P, K)
    bic = chi2 + (2 * K + 1) * np.log(len(t))
    print("K", K, "chi2", round(chi2, 1), "bic", round(bic, 1), "rms", round(float(np.std(y - X @ co)), 4))
    if best is None or bic < best[0]:
        best = (bic, K, co, chi2, X)
bic, K, co, chi2, X = best
print("chosen K", K, "chi2", chi2)

phi = t / P
T = X @ co
dTdphi = np.zeros(len(t))
for k in range(1, K + 1):
    a = co[2 * k - 1]
    b = co[2 * k]
    dTdphi += 2 * np.pi * k * (-a * np.sin(2 * np.pi * k * phi) + b * np.cos(2 * np.pi * k * phi))
print("slope percentiles", np.percentile(np.abs(dTdphi), [10, 50, 90, 100]))
sel = np.abs(dTdphi) > 0.15 * np.percentile(np.abs(dTdphi), 90)
print("using", sel.sum(), "of", len(t), "points")
dt = -(y - T) / dTdphi * P * 86400.0  # seconds
dterr = s / np.abs(dTdphi) * P * 86400.0
print("dt med/rms", np.median(dt[sel]), np.std(dt[sel]), "err median", np.median(dterr[sel]),
      "rms/err", np.std(dt[sel] / dterr[sel]))
# think of delay as function of time: compute a few time-binned means
order = np.argsort(t)
ts, dts, es = t[sel], dt[sel], dterr[sel]
for lo, hi in [(t.min(), 500), (500, 1000), (1000, 1400), (1400, t.max() + 1)]:
    mm = (ts >= lo) & (ts < hi)
    if mm.sum():
        w = 1 / es[mm] ** 2
        print("bin", lo, hi, "n", mm.sum(), "mean dt", round(float(np.sum(w * dts[mm]) / np.sum(w)), 1),
              "+-", round(float(1 / np.sqrt(np.sum(w))), 1))
np.savez(CACHE / f"gclk_{tic}_resid.npz", t=ts, dt=dts, err=es, all_t=t, all_dt=dt,
         all_err=dterr, sel=sel, K=K)
# simple linear baseline chi2
w = 1 / es
for name, cols in [("const", [np.ones(len(ts))]),
                   ("line", [np.ones(len(ts)), (ts - ts.mean()) / 1000])]:
    Xm = np.column_stack(cols)
    c = np.linalg.lstsq(Xm * w[:, None], dts * w, rcond=None)[0]
    rr = (dts - Xm @ c) * w
    print(name, "chi2", round(float(rr @ rr), 1), "dof", len(ts) - Xm.shape[1])
