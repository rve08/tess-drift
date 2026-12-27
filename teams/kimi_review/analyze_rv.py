"""Independent RV-only period search for TIC 32000625; NumPy only."""
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "teams/gpt/r5_rv_32000625.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
t = np.array([float(r["t"]) for r in rows])
y = np.array([float(r["rv"]) for r in rows])
err = np.array([float(r["err"]) for r in rows])
phase = np.array([float(r["phase"]) for r in rows])
ab_csv = np.array([float(r["ab"]) for r in rows])
u = np.hypot(err, 2.0)
tm = t.mean()
TAU = 2 * np.pi

# Only an offset and the short-period sine/cosine are nuisance parameters.
N = np.column_stack([np.ones(len(t)), np.sin(TAU * phase), np.cos(TAU * phase)])
Q = np.linalg.qr(N / u[:, None])[0]


def project(a):
    z = a / u[:, None] if a.ndim == 2 else a / u
    return z - Q @ (Q.T @ z)


z = project(y)
chi_inner = float(z @ z)


def kepler(m, e):
    m = (m + np.pi) % TAU - np.pi
    E = m + e * np.sin(m)
    for _ in range(12):
        d = (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12:
            break
    return E


def basis(f, e, m):
    E = kepler(TAU * (f * (t - tm) / 1000 + m), e)
    den = 1 - e * np.cos(E)
    return project(np.column_stack([np.cos(E) / den, np.sin(E) / den]))


def score(x, zz=z):
    f, e, m = x
    if not (1 / 3 <= f <= 10 and 0 <= e <= 0.85):
        return 1e6
    b = basis(f, e, m)
    coef = np.linalg.lstsq(b, zz, rcond=None)[0]
    r = zz - b @ coef
    return float(r @ r)


def nelder_mead(x, scales, maxiter=400):
    simplex = np.tile(np.array(x, float), (4, 1))
    for i in range(3):
        simplex[i + 1, i] += scales[i]
    values = np.array([score(v) for v in simplex])
    for _ in range(maxiter):
        order = np.argsort(values)
        simplex, values = simplex[order], values[order]
        if np.max(np.abs(simplex[1:] - simplex[0]) / scales) < 1e-7:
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
    return simplex[i], values[i]


# A coarse eccentric grid supplies independent starts for local refinement.
grid = []
for f in np.arange(1 / 3, 10.0001, 1 / 30):
    for e in (0, 0.38, 0.72):
        for m in (np.arange(8) / 8 if e else (0,)):
            grid.append((float(score((f, e, m))), f, e, m))
grid.sort()
starts = []
for item in grid:
    if all(abs(item[1] - old[1]) > 0.025 for old in starts):
        starts.append(item)
    if len(starts) == 60:
        break
fits = []
for _, f, e, m in starts:
    x, chi = nelder_mead((f, e, m), (0.006, 0.04, 0.015))
    fits.append((chi, *x))
fits.sort()
unique = []
for fit in fits:
    if all(abs(fit[1] - old[1]) > 0.01 for old in unique):
        unique.append(fit)
    if len(unique) == 10:
        break
best = unique[0]
chi_b, f_b, e_b, m_b = best


def details(x):
    f, e, m = x
    b = basis(f, e, m)
    coef = np.linalg.lstsq(b, z, rcond=None)[0]
    all_coef = np.linalg.lstsq(
        np.column_stack([N, np.cos(TAU * (f * (t - tm) / 1000 + m)),
                         np.sin(TAU * (f * (t - tm) / 1000 + m))]) / u[:, None],
        y / u, rcond=None)[0] if e == 0 else coef
    return coef


# Reproduce the published TESS template directly from its reported elements.
P, et, tp, K, omega = 750.6633538130316, 0.40211954624158114, 1958.60374398443, 393.8306710816961, np.deg2rad(10.650369467672688)
E = kepler(TAU * (t - tp) / P, et)
ccos = K * np.sin(omega)
csin = K * np.sqrt(1 - et**2) * np.cos(omega)
ab_recomputed = 299792.458 / 86400 * TAU / P * (csin * np.cos(E) - ccos * np.sin(E)) / (1 - et * np.cos(E))


def fixed_template(v):
    X = np.column_stack([N, v])
    coef = np.linalg.lstsq(X / u[:, None], y / u, rcond=None)[0]
    residual = (y - X @ coef) / u
    return float(residual @ residual), coef.tolist()


# Window/annual-alias scores at exactly the same model freedom.
def nelder_mead_fixed_f(x, ff, maxiter=400):
    scales = np.array([0.04, 0.015])
    simplex = np.tile(np.array(x, float), (3, 1))
    for i in range(2):
        simplex[i + 1, i] += scales[i]
    def objective(q):
        return score((ff, q[0], q[1]))
    values = np.array([objective(v) for v in simplex])
    for _ in range(maxiter):
        order = np.argsort(values)
        simplex, values = simplex[order], values[order]
        if np.max(np.abs(simplex[1:] - simplex[0]) / scales) < 1e-7:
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
    return simplex[i], float(values[i])


aliases = {}
for name, freq in {
    "P": f_b,
    "annual_plus": f_b + 1000 / 365.25,
    "annual_minus": abs(f_b - 1000 / 365.25),
}.items():
    ff = freq
    local = []
    for ee in (0, 0.38, 0.72):
        for mm in (np.arange(16) / 16 if ee else (0,)):
            local.append((score((ff, ee, mm)), ee, mm))
    coarse = min(local)
    if name == "P":
        xa, chia = nelder_mead((ff, coarse[1], coarse[2]), (0.006, 0.04, 0.015))
        aliases[name] = {"P_days": 1000 / xa[0], "e": xa[1], "chi2": chia}
    else:
        xa, chia = nelder_mead_fixed_f((coarse[1], coarse[2]), ff)
        aliases[name] = {"P_days": 1000 / ff, "e": xa[0], "chi2": chia}

# Parametric null: Gaussian errors at the actual Gaia epochs, with the inner
# sine/cosine always refitted. Compare the same coarse search, not one period.
rng = np.random.default_rng(32000625)
nsim = 1000
Z = project(np.tile(y[:, None], (1, nsim)) * 0 + rng.normal(size=(len(t), nsim)) * u[:, None])
null_chi0 = np.sum(Z * Z, axis=0)
null_max_gain = np.zeros(nsim)
for _, f, e, m in grid:
    b = basis(f, e, m)
    g = b.T @ b
    h = b.T @ Z
    coef = np.linalg.solve(g, h)
    gain = np.sum(h * coef, axis=0)
    null_max_gain = np.maximum(null_max_gain, gain)
observed_coarse_gain = chi_inner - grid[0][0]
null_exceed = int(np.sum(null_max_gain >= observed_coarse_gain))

# Profile eccentricity, optimizing frequency and phase at each fixed value.
def nelder_mead_fixed_e(x, ee, maxiter=300):
    scales = np.array([0.004, 0.01])
    simplex = np.tile(np.array(x, float), (3, 1))
    for i in range(2):
        simplex[i + 1, i] += scales[i]
    def objective(q):
        return score((q[0], ee, q[1]))
    values = np.array([objective(v) for v in simplex])
    for _ in range(maxiter):
        order = np.argsort(values)
        simplex, values = simplex[order], values[order]
        if np.max(np.abs(simplex[1:] - simplex[0]) / scales) < 1e-7:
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
    return float(np.min(values))


e_profile = []
for ee in np.linspace(max(0, e_b - 0.2), min(0.85, e_b + 0.2), 17):
    chi = nelder_mead_fixed_e((f_b, m_b), ee)
    e_profile.append((float(ee), float(chi)))

result = {
    "n": len(t),
    "baseline_days": float(np.ptp(t)),
    "inner_chi2": chi_inner,
    "best": {"P_days": 1000 / f_b, "e": e_b, "phase": m_b % 1, "chi2": chi_b,
             "outer_linear_coefficients": details(best[1:]).tolist()},
    "modes": [{"P_days": 1000 / f, "e": e, "chi2": chi} for chi, f, e, m in unique],
    "coarse_best": {"P_days": 1000 / grid[0][1], "e": grid[0][2],
                    "chi2": grid[0][0], "gain": observed_coarse_gain},
    "null": {"simulations": nsim, "exceedances": null_exceed,
             "upper_fap": (null_exceed + 1) / (nsim + 1),
             "max_gain_quantiles": np.percentile(null_max_gain, [50, 90, 99]).tolist()},
    "aliases": aliases,
    "tess_fixed_from_elements": fixed_template(ab_recomputed),
    "tess_fixed_csv_ab": fixed_template(ab_csv),
    "ab_csv_minus_recomputed_max": float(np.max(np.abs(ab_csv - ab_recomputed))),
    "e_profile": e_profile,
}
with (Path(__file__).parent / "rv_results.json").open("w") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
