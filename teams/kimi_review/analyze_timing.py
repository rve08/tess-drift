"""Independent instantaneous-delay check of the RV annual alias."""
import csv
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
with (root / "timings_32000625.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
t = np.array([float(r["time_btjd"]) for r in rows])
y = np.array([float(r["oc_seconds"]) for r in rows])
is_primary = np.array([r["eclipse_type"] == "p" for r in rows])
err = np.array([float(r["err_seconds"]) for r in rows])
jitter = np.where(is_primary, 15.0, 18.0)
u = np.sqrt(err**2 + 5.0**2 + jitter**2)
epoch, span = 2679.412642144862, 2682.1499003481713
TAU = 2 * np.pi
N = np.column_stack([is_primary.astype(float), (~is_primary).astype(float), (t - epoch) / span])
Q = np.linalg.qr(N / u[:, None])[0]


def project(a):
    z = a / u[:, None] if a.ndim == 2 else a / u
    return z - Q @ (Q.T @ z)


z = project(y)
chi_line = float(z @ z)


def kepler(m, e):
    m = (m + np.pi) % TAU - np.pi
    E = m + e * np.sin(m)
    for _ in range(15):
        d = (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12:
            break
    return E


def score(x):
    f, e, m = x
    if not (0.05 <= f <= 25 and 0 <= e <= 0.9):
        return 1e9
    E = kepler(TAU * (f * (t - epoch) / 1000 + m), e)
    B = project(np.column_stack([np.cos(E) - e, np.sin(E)]))
    coef = np.linalg.lstsq(B, z, rcond=None)[0]
    residual = z - B @ coef
    return float(residual @ residual)


def nelder_mead(x, maxiter=600):
    scales = np.array([0.006, 0.04, 0.015])
    simplex = np.tile(np.array(x, float), (4, 1))
    for i in range(3):
        simplex[i + 1, i] += scales[i]
    values = np.array([score(v) for v in simplex])
    for _ in range(maxiter):
        order = np.argsort(values)
        simplex, values = simplex[order], values[order]
        if np.max(np.abs(simplex[1:] - simplex[0]) / scales) < 1e-8:
            break
        centroid = simplex[:3].mean(axis=0)
        xr = centroid + (centroid - simplex[3])
        fr = score(xr)
        if values[0] <= fr < values[2]:
            simplex[3], values[3] = xr, fr
        elif fr < values[0]:
            xe = centroid + 2 * (xr - centroid)
            fe = score(xe)
            simplex[3], values[3] = (xe, fe) if fe < fr else (xr, fr)
        else:
            xc = centroid + 0.5 * ((xr if fr < values[3] else simplex[3]) - centroid)
            fc = score(xc)
            if fc < min(fr, values[3]):
                simplex[3], values[3] = xc, fc
            else:
                simplex[1:] = simplex[0] + 0.5 * (simplex[1:] - simplex[0])
                values[1:] = [score(v) for v in simplex[1:]]
    i = np.argmin(values)
    return simplex[i], float(values[i])


def elements(x):
    f, e, m = x
    E = kepler(TAU * (f * (t - epoch) / 1000 + m), e)
    B = project(np.column_stack([np.cos(E) - e, np.sin(E)]))
    A, Bcoef = np.linalg.lstsq(B, z, rcond=None)[0]
    K = np.hypot(A, Bcoef / np.sqrt(1 - e**2))
    omega = np.arctan2(A, Bcoef / np.sqrt(1 - e**2)) % TAU
    tp = epoch - m * 1000 / f
    return {"P_days": 1000 / f, "e": e, "K_seconds": K,
            "omega_degrees": np.rad2deg(omega), "Tperi_btjd": tp}


def nelder_mead_fixed_period(x, period, maxiter=500):
    scales = np.array([0.04, 0.015])
    simplex = np.tile(np.array(x, float), (3, 1))
    for i in range(2):
        simplex[i + 1, i] += scales[i]
    f = 1000 / period
    def objective(q):
        return score((f, q[0], q[1]))
    values = np.array([objective(v) for v in simplex])
    for _ in range(maxiter):
        order = np.argsort(values)
        simplex, values = simplex[order], values[order]
        if np.max(np.abs(simplex[1:] - simplex[0]) / scales) < 1e-8:
            break
        centroid = simplex[:2].mean(axis=0)
        xr = centroid + (centroid - simplex[2])
        fr = objective(xr)
        if values[0] <= fr < values[1]:
            simplex[2], values[2] = xr, fr
        elif fr < values[0]:
            xe = centroid + 2 * (xr - centroid)
            fe = objective(xe)
            simplex[2], values[2] = (xe, fe) if fe < fr else (xr, fr)
        else:
            xc = centroid + 0.5 * ((xr if fr < values[2] else simplex[2]) - centroid)
            fc = objective(xc)
            if fc < min(fr, values[2]):
                simplex[2], values[2] = xc, fc
            else:
                simplex[1:] = simplex[0] + 0.5 * (simplex[1:] - simplex[0])
                values[1:] = [objective(v) for v in simplex[1:]]
    i = np.argmin(values)
    q = simplex[i]
    return np.array([f, q[0], q[1]]), float(values[i])


results = {"linear_chi2": chi_line, "fits": {}}
for name, period in [("free", 750.66), ("annual_alias", 710.0), ("rival", 385.0), ("long", 1477.6)]:
    trials = []
    for e in (0.0, 0.38, 0.72):
        for m in (np.arange(12) / 12 if e else (0.0,)):
            x = np.array([1000 / period, e, m])
            if name == "free" and (e != 0.38 or m != 0):
                continue
            if name == "free":
                x[2] = 0.9602292352477946
            trials.append((score(x), x))
    trials.sort(key=lambda q: q[0])
    fits = []
    for _, x in trials[:8]:
        fits.append(nelder_mead(x) if name == "free" else nelder_mead_fixed_period(x[1:], period))
    x, chi = min(fits, key=lambda q: q[1])
    results["fits"][name] = {"chi2": chi, **elements(x)}

with (root / "timing_results.json").open("w") as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
