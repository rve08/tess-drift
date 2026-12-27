"""Independent single-lined Keplerian fit to Gaia DR4 RVs of TIC 150085705.

Job 41-gpt-0-kill-giant.  This script does not use the Gaia NSS orbit or the
photometric period to find the RV period.  Time = obs_time_rv - 1802.5 (BTJD).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, minimize
from scipy.signal import find_peaks

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "giant" / "gaia"
OUT = TEAM / "cache" / "giant"
SEED = 150085705
TREF = 800.0


def load():
    d = pd.read_csv(D / "RVS_SINGLE.csv")
    d["t"] = d["obs_time_rv"] - 1802.5
    d = d[d.rv_validity_flag.astype(str).str.lower().isin(["true", "1"])].copy()
    d.sort_values("t", inplace=True)
    return d


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -50, 50)))


def unpack(theta, tref=TREF):
    logP, phi0, loge, omega, logK, gamma, logj = theta
    P = np.exp(logP)
    e = 0.95 * sigmoid(loge)
    return P, tref + phi0 * P, e, omega, np.exp(logK), gamma, np.exp(logj)


def rv_model(t, theta, tref=TREF):
    P, tp, e, omega, K, gamma, _jitter = unpack(theta, tref)
    M = 2 * np.pi * (t - tp) / P
    E = M.copy()
    for _ in range(12):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = np.arctan2(np.sqrt(1 - e * e) * np.sin(E), np.cos(E) - e)
    return gamma + K * (np.cos(nu + omega) + e * np.cos(omega))


def nll(theta, t, y, sig, tref=TREF):
    try:
        mu = rv_model(t, theta, tref)
        jit = np.exp(theta[6])
    except Exception:
        return 1e100
    var = sig * sig + jit * jit
    r = y - mu
    return 0.5 * float(np.sum(r * r / var + np.log(2 * np.pi * var)))


def bounds():
    return [
        (np.log(20.0), np.log(1000.0)),
        (-2.0, 3.0),             # phase at TREF, in cycles
        (-8.0, 8.0),             # e = 0.95 sigmoid
        (-8.0, 14.0),            # angle, unbounded cycles
        (np.log(0.1), np.log(400.0)),
        (-200.0, 300.0),
        (np.log(0.005), np.log(100.0)),
    ]


def fixed_p_nll(x, P, t, y, sig):
    theta = np.array([np.log(P), x[0], x[1], x[2], x[3], x[4], x[5]])
    return nll(theta, t, y, sig)


def fit_fixed_p(P, t, y, sig, seed=SEED, iterations=150):
    deer = differential_evolution(
        fixed_p_nll,
        args=(P, t, y, sig),
        bounds=[bounds()[2], bounds()[1], bounds()[3], bounds()[4], bounds()[5], bounds()[6]],
        seed=seed + int(P * 1000) % 100000,
        maxiter=iterations,
        popsize=10,
        tol=2e-4,
        polish=False,
        updating="immediate",
        workers=1,
        disp=False,
    )
    x0 = [deer.x[1], deer.x[0], deer.x[2], deer.x[3], deer.x[4], deer.x[5]]
    rr = minimize(
        fixed_p_nll,
        x0,
        args=(P, t, y, sig),
        method="L-BFGS-B",
        bounds=[bounds()[1], bounds()[2], bounds()[3], bounds()[4], bounds()[5], bounds()[6]],
        options={"maxiter": 3000, "ftol": 1e-12, "gtol": 1e-7, "maxls": 40},
    )
    x = rr.x
    theta = np.array([np.log(P), x[0], x[1], x[2], x[3], x[4], x[5]])
    return theta, float(rr.fun)


def fit_free(theta0, t, y, sig):
    rr = minimize(
        nll,
        theta0,
        args=(t, y, sig),
        method="L-BFGS-B",
        bounds=bounds(),
        options={"maxiter": 6000, "ftol": 1e-13, "gtol": 1e-8, "maxls": 80},
    )
    return rr.x, float(rr.fun), rr


def circular_fit(t, y, sig):
    """Best circular sinusoid with jitter, full P search."""
    def nllc(x):
        P, phi0, logK, gamma, logj = x
        K = np.exp(logK)
        # RV = gamma + K cos(2 pi (t-tref)/P - phi)
        mu = gamma + K * np.cos(
            2 * np.pi * (t - TREF) / P - phi0
        )
        jit = np.exp(logj)
        var = sig * sig + jit * jit
        r = y - mu
        return 0.5 * float(np.sum(r * r / var + np.log(2 * np.pi * var)))
    # Use circular LS peak values as starts
    res = []
    for P in np.geomspace(20, 1000, 60):
        for ph in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            x0 = [P, ph, np.log(40.0), float(np.mean(y)), np.log(2.0)]
            rr = minimize(
                nllc,
                x0,
                method="L-BFGS-B",
                bounds=[(20, 1000), (-20, 20), (np.log(.01), np.log(500)),
                        (-200, 300), (np.log(.005), np.log(100))],
                options={"maxiter": 1500, "ftol": 1e-12},
            )
            res.append((float(rr.fun), rr.x))
    res.sort(key=lambda z: z[0])
    return res[0][1], res[0][0]


def linear_fit(t, y, sig):
    def nll1(x):
        gamma, slope, logj = x
        mu = gamma + slope * (t - TREF)
        jit = np.exp(logj)
        var = sig * sig + jit * jit
        r = y - mu
        return 0.5 * float(np.sum(r * r / var + np.log(2 * np.pi * var)))
    rr = minimize(
        nll1,
        [float(np.mean(y)), 0.0, np.log(np.std(y))],
        method="L-BFGS-B",
        bounds=[(-200, 300), (-2, 2), (np.log(.005), np.log(100))],
    )
    return rr.x, float(rr.fun)


def constant_fit(t, y, sig):
    def nll0(x):
        gamma, logj = x
        mu = gamma
        jit = np.exp(logj)
        var = sig * sig + jit * jit
        r = y - mu
        return 0.5 * float(np.sum(r * r / var + np.log(2 * np.pi * var)))
    rr = minimize(
        nll0,
        [float(np.mean(y)), np.log(np.std(y))],
        method="L-BFGS-B",
        bounds=[(-200, 300), (np.log(.005), np.log(100))],
    )
    return rr.x, float(rr.fun)


def mass_function(P_days, K_kms, e):
    """Binary mass function in solar masses; K in km/s, P in days."""
    G = 6.67430e-11
    Msun = 1.988409870698051e30
    P = P_days * 86400.0
    K = K_kms * 1000.0
    return P * K**3 * (1 - e * e) ** 1.5 / (2 * np.pi * G) / Msun


def solve_companion_mass(fm, m1, i=90.0):
    """Solve m2^3/(m1+m2)^2 = fm/sin(i)^3 for m2, given m1."""
    import scipy.optimize as so
    f = fm / np.sin(np.radians(i)) ** 3
    fun = lambda m2: m2**3 / (m1 + m2) ** 2 - f
    return so.brentq(fun, 1e-5, 1000.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", type=int, default=0)
    args = ap.parse_args()
    d = load()
    t = d.t.to_numpy()
    y = d.radial_velocity.to_numpy()
    sig = d.radial_velocity_error.to_numpy()
    n = len(t)
    span = t.max() - t.min()
    print("N", n, "span", span, "y range", y.min(), y.max(), flush=True)

    # Circular (first harmonic) scan used only to propose periods.
    fs = np.arange(1 / 1000.0, 1 / 20.0, 1 / (20 * span))
    w = 1 / sig**2
    dc = np.empty(len(fs))
    for i, f in enumerate(fs):
        X = np.column_stack([np.ones(n), np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)])
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
        dc[i] = np.sum(w * (y - X @ b) ** 2)
    dchi = dc[0] - dc
    pk, _ = find_peaks(dchi, distance=5, prominence=2)
    order = pk[np.argsort(dchi[pk])[::-1]]
    peaks = []
    for i in order:
        if all(abs(fs[i] - p[0]) > 2e-5 for p in peaks):
            peaks.append((float(fs[i]), float(dchi[i])))
        if len(peaks) >= 20:
            break
    np.savez(OUT / "rv_periodogram.npz", freq=fs, dchi2=dchi)
    print("top LS peaks:", [(round(1 / f, 4), round(v, 1)) for f, v in peaks[:12]], flush=True)

    # Full eccentric fits from the strongest distinct circular peaks and their
    # first sub/super-harmonics.  This is our independent period search.
    candidates = []
    for f, _v in peaks[:15]:
        for mult in (1.0, 2.0, 0.5):
            P = mult / f
            if 20 <= P <= 1000 and all(abs(np.log(P / p)) > 0.003 for p in candidates):
                candidates.append(float(P))
    print("fitting", len(candidates), "period candidates", flush=True)
    fitted = []
    for i, P in enumerate(candidates):
        theta, fun = fit_fixed_p(P, t, y, sig)
        th2, fun2, rr = fit_free(theta, t, y, sig)
        fitted.append((fun2, th2, P))
        print(
            i + 1, "seedP", round(P, 4), "Pfit", round(np.exp(th2[0]), 4),
            "e", round(unpack(th2)[2], 4), "K", round(unpack(th2)[4], 2),
            "lnL", round(-fun2, 3), flush=True,
        )
    fitted.sort(key=lambda z: z[0])
    # Deduplicate refined solutions by period and collect distinct local minima.
    distinct = []
    for fun2, th, seedP in fitted:
        P = np.exp(th[0])
        if all(abs(P - np.exp(z[1][0])) / P > 0.01 for z in distinct):
            distinct.append((fun2, th, seedP))
    rows = []
    for fun2, th, seedP in distinct[:20]:
        P, tp, e, omega, K, gamma, jit = unpack(th)
        npar = 7
        bic = npar * np.log(n) + 2 * fun2
        rows.append(
            dict(
                seed_P=seedP, P=P, tp_BTJD=tp, e=e, omega_rad=omega,
                omega_deg=np.degrees(omega) % 360, K_kms=K, gamma_kms=gamma,
                jitter_kms=jit, lnL=-fun2, BIC=bic,
                chi2_formal=float(np.sum(((y - rv_model(t, th)) / sig) ** 2)),
                mass_function_msun=mass_function(P, K, e),
            )
        )
    fit_table = pd.DataFrame(rows)
    best_fun, best_theta, best_seed = distinct[0]
    global_path = OUT / "rv_global_theta.npy"
    if global_path.exists():
        thg = np.load(global_path)
        fg = float(nll(thg, t, y, sig))
        if fg < best_fun:
            best_fun, best_theta, best_seed = fg, thg, np.nan
            Pg, tpg, eg, omegag, Kg, gammag, jitg = unpack(thg)
            fit_table = pd.concat(
                [
                    pd.DataFrame(
                        [dict(
                            seed_P=np.nan, P=Pg, tp_BTJD=tpg, e=eg, omega_rad=omegag,
                            omega_deg=np.degrees(omegag) % 360, K_kms=Kg, gamma_kms=gammag,
                            jitter_kms=jitg, lnL=-fg, BIC=7 * np.log(n) + 2 * fg,
                            chi2_formal=float(np.sum(((y - rv_model(t, thg)) / sig) ** 2)),
                            mass_function_msun=mass_function(Pg, Kg, eg),
                        )]
                    ),
                    fit_table,
                ],
                ignore_index=True,
            )
    fit_table = fit_table.sort_values("lnL", ascending=False).reset_index(drop=True)
    fit_table.to_csv(TEAM / "giant_rv_models.csv", index=False)
    print(fit_table.to_string(index=False), flush=True)

    P, tp, e, omega, K, gamma, jit = unpack(best_theta)
    npar = 7
    chi2 = float(np.sum(((y - rv_model(t, best_theta)) / sig) ** 2))
    print("BEST", fit_table.iloc[0].to_dict(), "seed", best_seed, flush=True)

    # Comparison models: constant, linear, circular sinusoid.
    cpar, cfun = constant_fit(t, y, sig)
    lpar, lfun = linear_fit(t, y, sig)
    cipar, cifun = circular_fit(t, y, sig)
    models = [
        dict(model="constant", k=2, lnL=-cfun, BIC=2 * np.log(n) + 2 * cfun),
        dict(model="linear", k=3, lnL=-lfun, BIC=3 * np.log(n) + 2 * lfun),
        dict(model="circular_sinusoid", k=5, lnL=-cifun, BIC=5 * np.log(n) + 2 * cifun),
        dict(model="eccentric_Keplerian", k=7, lnL=-best_fun, BIC=7 * np.log(n) + 2 * best_fun),
    ]
    mtab = pd.DataFrame(models)
    mtab["dBIC_vs_best"] = mtab.BIC - 7 * np.log(n) + 2 * best_fun
    mtab.to_csv(TEAM / "giant_rv_model_comparison.csv", index=False)
    print(mtab.to_string(index=False), flush=True)

    summary = dict(
        n_rv=n, span_days=float(span), P=float(P), tp_BTJD=float(tp), e=float(e),
        omega_rad=float(omega), omega_deg=float(np.degrees(omega) % 360), K=float(K),
        gamma=float(gamma), jitter=float(jit), lnL=float(-best_fun),
        chi2_formal=chi2, dof=n - 7, BIC=float(7 * np.log(n) + 2 * best_fun),
        mass_function=float(mass_function(P, K, e)),
        f_m_solar=float(mass_function(P, K, e)),
    )
    for m1 in (0.5, 1.0, 3.0, 7.0, 9.0):
        summary[f"m2_for_m1_{m1}"] = float(solve_companion_mass(summary["mass_function"], m1))
    (OUT / "rv_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)

    if args.bootstrap > 0:
        rng = np.random.default_rng(SEED + 41)
        mu = rv_model(t, best_theta)
        jit = np.exp(best_theta[6])
        boots = []
        bnds = bounds()
        for b in range(args.bootstrap):
            yb = mu + rng.normal(0, np.sqrt(sig * sig + jit * jit))
            rb = minimize(
                nll, best_theta, args=(t, yb, sig), method="L-BFGS-B", bounds=bnds,
                options={"maxiter": 1200, "ftol": 1e-11, "gtol": 1e-6, "maxls": 60},
            )
            Pb, tpb, eb, omegab, Kb, gamb, jitb = unpack(rb.x)
            boots.append((Pb, tpb, eb, omegab, Kb, gamb, jitb,
                          mass_function(Pb, Kb, eb), float(-rb.fun)))
            if (b + 1) % 100 == 0:
                print("bootstrap", b + 1, flush=True)
        bdf = pd.DataFrame(
            boots, columns=["P", "tp_BTJD", "e", "omega_rad", "K_kms", "gamma_kms",
                            "jitter_kms", "mass_function", "lnL"]
        )
        bdf.to_csv(TEAM / "giant_rv_bootstrap.csv", index=False)
        print(bdf.describe(percentiles=[0.025, 0.16, 0.5, 0.84, 0.975]).to_string(), flush=True)


if __name__ == "__main__":
    main()
