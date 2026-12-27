"""Measure eclipse-timing phase shifts per TESS sector and compare the outer orbit."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "dark_weight"
V = pd.read_csv(D / "gaia" / "vari_eclipsing_binary.csv").iloc[0]
FREQ = float(V.frequency)
REF_BTJD = float(V.reference_time) - 1802.5
OUTER = pd.read_csv(D / "gaia" / "nss_two_body_orbit.csv").iloc[0]

files = sorted((D / "tess").glob("*.npz"), key=lambda p: int(p.stem))
sectors = [int(p.stem) for p in files]
data = []
for p in files:
    z = np.load(p, allow_pickle=True)
    t = z["t"].astype(float)
    f = z["f"].astype(float)
    y = f / np.median(f)
    data.append(dict(t=t, y=y, n=len(t)))

shifts = np.zeros(len(files))


def template_fit(shifts, K=24):
    ts = [data[i]["t"] for i in range(len(files))]
    ys = [data[i]["y"] for i in range(len(files))]
    t = np.concatenate(ts); y = np.concatenate(ys)
    grp = np.concatenate([np.full(data[i]["n"], i) for i in range(len(files))])
    ph = (FREQ * (t - REF_BTJD) - shifts[grp]) % 1.0
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    X = np.column_stack(cols)
    q = np.linalg.lstsq(X, y, rcond=None)[0]
    model = X @ q
    return q, t, y, grp, float(np.sum((y - model) ** 2)), model


for it in range(7):
    q, t, y, grp, rss, model = template_fit(shifts)
    print("iter", it, "rss", round(rss, 3), "rms", round(np.sqrt(rss / len(y)), 5), flush=True)
    phase_grid = np.linspace(0, 1, 2001)
    tg = np.full(len(phase_grid), q[0])
    for k in range(1, 25):
        tg += q[2 * k - 1] * np.cos(2 * np.pi * k * phase_grid) + q[2 * k] * np.sin(2 * np.pi * k * phase_grid)
    tg_closed = np.r_[tg, tg[0]]
    phase_closed = np.r_[phase_grid, 1.0]
    new = shifts.copy()
    for i in range(len(files)):
        ti = data[i]["t"]; yi = data[i]["y"]; raw = (FREQ * (ti - REF_BTJD)) % 1.0

        def chi(d):
            ph = (raw - d) % 1.0
            return float(np.sum((yi - np.interp(ph, phase_closed, tg_closed)) ** 2))

        grid = np.linspace(-0.10, 0.10, 401)
        vals = np.array([chi(d) for d in grid])
        j = int(np.argmin(vals))
        lo = grid[max(0, j - 2)]; hi = grid[min(len(grid) - 1, j + 2)]
        rr = minimize_scalar(chi, bounds=(lo, hi), method="bounded", options={"xatol": 1e-6})
        new[i] = rr.x
        print(i + 1, sectors[i], "shift", round(rr.x, 5), "chi", round(rr.fun, 2), flush=True)
    # remove the arbitrary common phase gauge
    w = np.array([d["n"] for d in data])
    new -= np.sum(w * new) / np.sum(w)
    shifts = new

q, t, y, grp, rss, model = template_fit(shifts, K=24)
rows = []
for i, p in enumerate(files):
    sel = grp == i
    ti = t[sel]; yi = y[sel]
    print(sectors[i], "n", len(ti), "tmean", round(float(ti.mean()), 1),
          "delay_s", round(float(shifts[i] / FREQ * 86400), 1), flush=True)
    rows.append(dict(sector=sectors[i], n=int(sel.sum()), t_mean=float(ti.mean()),
                     phase_shift=float(shifts[i]), delay_s=float(shifts[i] / FREQ * 86400)))
oc = pd.DataFrame(rows)
oc.to_csv(TEAM / "dark_weight_tess_oc.csv", index=False)
print(oc.to_string(index=False))

# Fit the predicted outer-orbit light-time curve to these 12 sector delays.
tcl = oc.t_mean.to_numpy(); ycl = oc.delay_s.to_numpy()
P = float(OUTER.period); e = float(OUTER.eccentricity)
tp = 936.875 + float(OUTER.t_periastron)
E = np.linspace(0, 2 * np.pi, 200000)
def Kepler_E(M):
    E = M.copy()
    for _ in range(30):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E
Ex = Kepler_E(2 * np.pi * (tcl - tp) / P)
b1 = np.cos(Ex) - e
b2 = np.sqrt(1 - e * e) * np.sin(Ex)
X = np.column_stack([np.ones(len(tcl)), b1, b2])
co = np.linalg.lstsq(X, ycl, rcond=None)[0]
resid = ycl - X @ co
print("outer fit constant,C,D", co, "rms", np.sqrt(np.mean(resid ** 2)))
print("semiamp from C,D", np.hypot(co[1], co[2] / np.sqrt(1 - e * e)))
np.savez(TEAM / "dark_weight_tess_template.npz", t=t, y=y, model=model, grp=grp, shifts=shifts, q=q)
