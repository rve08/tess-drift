"""Fit Gaia DR4 per-visit RVS speeds alone for the nine speed leads.

Rule: teams/deepseek2/RULE_speeds_nine.md
Models: constant, line, parabola, stretched (eccentric Kepler) orbit.
Uses scipy; WLS with sigma = radial_velocity_error (floor 0.1 km/s).
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "speeds9"
OUT = TEAM / "speeds_nine.csv"
RULE = TEAM / "RULE_speeds_nine.md"

NINE = [
    "63562828",
    "232530517",
    "258090106",
    "194386142",
    "49086824",
    "241124870",
    "28006159",
    "354158980",
    "39718089",
]
GAIA = {
    "63562828": "300608235676352512",
    "232530517": "1480984133313085824",
    "258090106": "1298281378502055296",
    "194386142": "379790149667277824",
    "49086824": "2939349074769032064",
    "241124870": "360074463074725120",
    "28006159": "1894125215132974080",
    "354158980": "406816763954160768",
    "39718089": "1011157007967734272",
}

# fixed search grid (rule)
P_MIN, P_MAX = 300.0, 6000.0
OVERSAMPLE = 8
P0_N = 48
E_GRID = (0.35, 0.65)


def load_rv(tic):
    d = pd.read_csv(CACHE / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m].copy()
    q["t"] = q["obs_time_rv"].astype(float)  # days since J2010.0
    q["v"] = rv[m].astype(float)
    q["s"] = np.maximum(er[m].astype(float), 0.1)
    q = q.sort_values("t").reset_index(drop=True)
    return q


def kepler_E(M, e):
    """Solve E - e sin E = M. M any shape."""
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(25):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E = E - dE
        if np.max(np.abs(dE)) < 1e-11:
            break
    return E


def orbit_basis(t_ref, span, P, e, p0):
    """TC, TS shape (len(P), n) for arrays P, scalar e, p0 (p0 shape broadcastable)."""
    tau = (t_ref[None, :] - t_ref[0]) / span  # placeholder replaced below
    raise NotImplementedError


def profile_chi2(t, v, s, P, e, p0, tref, span):
    """Weighted LS chi2 for gamma + A TC + B TS at fixed (P,e,p0)."""
    P = np.atleast_1d(np.asarray(P, float))
    tt = (t - tref)
    M = 2 * np.pi * (tt[None, :] / P[:, None] - p0)
    E = kepler_E(M, e)
    den = 1 - e * np.cos(E)
    C = np.cos(E) / den
    S = np.sin(E) / den
    w = 1.0 / s
    D = np.empty((P.size, len(t), 3))
    D[:, :, 0] = w
    D[:, :, 1] = C * w
    D[:, :, 2] = S * w
    y = v * w
    # QR per row via normal equations with linalg.lstsq on tiny matrices
    out = np.empty(P.size)
    for i in range(P.size):
        coef, resid, rank, sv = np.linalg.lstsq(D[i], y, rcond=None)
        r = y - D[i] @ coef
        out[i] = r @ r
    return out


def best_stretched_grid(t, v, s, tref, span):
    """Full grid search over P (log-uniform freq), e in E_GRID, p0 in 48 phases.

    Returns (best dict, all info).
    """
    w = 1.0 / s
    y = v * w
    q0 = w / np.linalg.norm(w)
    ry = y - (y @ q0) * q0
    ry2 = ry @ ry
    chi2_const = y @ y - (y @ q0) ** 2

    # parabola design in tau (weighted), QR
    tau = (t - tref) / span
    Q = np.column_stack([np.ones_like(tau), tau, tau**2]) * w[:, None]
    qq, _ = np.linalg.qr(Q)
    cpar, *_ = np.linalg.lstsq(Q, y, rcond=None)
    rpar = y - Q @ cpar
    chi2_par = rpar @ rpar

    fmin, fmax = 1.0 / P_MAX, 1.0 / P_MIN
    df = 1.0 / (OVERSAMPLE * span)
    nf = int(np.ceil((fmax - fmin) / df)) + 1
    fs = np.linspace(fmin, fmax, nf)
    Ps = 1.0 / fs
    tt = t - tref
    p0s = np.arange(P0_N) / P0_N

    best = None
    top = []
    for e in E_GRID:
        for p0 in p0s:
            M = 2 * np.pi * (tt[None, :] / Ps[:, None] - p0)
            E = kepler_E(M, e)
            den = 1 - e * np.cos(E)
            C = np.cos(E) / den
            S = np.sin(E) / den
            # columns weighted
            c = C * w[None, :]
            s2 = S * w[None, :]
            c -= (c @ q0)[:, None] * q0[None, :]
            c0sq = np.sum(c * c, axis=1)
            cn = np.sqrt(c0sq)
            good1 = cn > 0
            q1 = np.zeros_like(c)
            q1[good1] = c[good1] / cn[good1, None]
            s2 -= (s2 @ q0)[:, None] * q0[None, :]
            s2 -= np.sum(s2 * q1, axis=1)[:, None] * q1
            s0sq = np.sum(s2 * s2, axis=1)
            sn = np.sqrt(np.maximum(s0sq, 0))
            good2 = sn > 0
            q2 = np.zeros_like(s2)
            q2[good2] = s2[good2] / sn[good2, None]
            # small norms mean degenerate with const; chi2 just has less projection
            p1 = q1 @ ry
            p2 = q2 @ ry
            chi2 = ry2 - p1 * p1 - p2 * p2
            i = int(np.argmin(chi2))
            rec = (float(chi2[i]), float(Ps[i]), float(e), float(p0))
            top.append(rec)
            if best is None or rec[0] < best[0]:
                best = rec
    top.sort()
    return best, top, chi2_const, chi2_par, nf


def profile_with_lin(t, v, s, P, e, p0, tref, span, extras=None):
    """Return chi2, coef, residual for orbit model, optionally + polynomial extras."""
    M = 2 * np.pi * ((t - tref) / P - p0)
    E = kepler_E(M, e)
    den = 1 - e * np.cos(E)
    C = np.cos(E) / den
    S = np.sin(E) / den
    cols = [np.ones_like(t), C, S]
    if extras is not None:
        tau = (t - tref) / span
        cols += [tau**k for k in extras]
    D = np.column_stack(cols)
    w = 1.0 / s
    coef, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
    r = (v - D @ coef) * w
    return r @ r, coef, r


E_MAX = 0.90


def refine_orbit(t, v, s, start, tref, span, max_nfev=200):
    """Continuously refine (logP, e, p0) minimising profile chi2, bounded to the rule.

    Bounds: P in [P_MIN, P_MAX], e in [0, E_MAX]; p0 is periodic (unbounded).
    """
    def fun(x):
        logP, e, p0 = x
        P = np.exp(logP)
        if e < 0 or e > E_MAX or P < P_MIN or P > P_MAX:
            return 1e30
        M = 2 * np.pi * ((t - tref) / P - p0)
        E = kepler_E(M, e)
        den = 1 - e * np.cos(E)
        C = np.cos(E) / den
        S = np.sin(E) / den
        w = 1.0 / s
        D = np.column_stack([w, C * w, S * w])
        y = v * w
        q, *_ = np.linalg.lstsq(D, y, rcond=None)
        r = y - D @ q
        return r @ r

    x0 = np.array([np.log(start[1]), np.clip(start[2], 0.0, E_MAX), start[3]])
    bounds = [(np.log(P_MIN), np.log(P_MAX)), (0.0, E_MAX), (-0.5, 1.5)]
    res = minimize(fun, x0, method="Nelder-Mead", bounds=bounds,
                   options={"maxiter": 600, "xatol": 1e-6, "fatol": 1e-7})
    x = res.x
    res2 = minimize(fun, x, method="Powell", bounds=bounds,
                    options={"maxiter": 400, "xtol": 1e-6, "ftol": 1e-7})
    if res2.fun < res.fun:
        x = res2.x
    # evaluate and pick the better of grid start / refined
    P = float(np.exp(x[0]))
    e = float(np.clip(x[1], 0.0, E_MAX))
    p0 = float(x[2] % 1.0)
    chi2, coef, r = profile_with_lin(t, v, s, P, e, p0, tref, span)
    if chi2 > start[0]:  # never return worse than the grid start
        P, e, p0 = float(start[1]), float(start[2]), float(start[3])
        chi2, coef, r = profile_with_lin(t, v, s, P, e, p0, tref, span)
    return dict(chi2=float(chi2), P=P, e=e, p0=p0, gamma=float(coef[0]),
                A=float(coef[1]), B=float(coef[2]), resid_w=r)


def circular_grid(t, v, s, tref, span):
    """Best circular sine (e=0) over the same P range and phases.

    v = gamma + A cos(2 pi tau/P) + B sin(...) ; linear for each P.
    """
    w = 1.0 / s
    y = v * w
    q0 = w / np.linalg.norm(w)
    ry = y - (y @ q0) * q0
    ry2 = ry @ ry
    fmin, fmax = 1.0 / P_MAX, 1.0 / P_MIN
    df = 1.0 / (OVERSAMPLE * span)
    nf = int(np.ceil((fmax - fmin) / df)) + 1
    fs = np.linspace(fmin, fmax, nf)
    Ps = 1.0 / fs
    tt = t - tref
    best = None
    for P in Ps:
        M = 2 * np.pi * tt / P
        c = np.cos(M) * w
        sn = np.sin(M) * w
        c -= (c @ q0) * q0
        sn -= (sn @ q0) * q0
        cc = c @ c
        ss = sn @ sn
        cs = c @ sn
        det = cc * ss - cs * cs
        if det <= 1e-12 * (cc * ss + 1e-300):
            continue
        pc = c @ ry
        ps = sn @ ry
        # solve [[cc,cs],[cs,ss]] [a,b] = [pc,ps]
        a = (ss * pc - cs * ps) / det
        b = (-cs * pc + cc * ps) / det
        chi2 = ry2 - (a * pc + b * ps)
        rec = (float(chi2), float(P), a, b)
        if best is None or rec[0] < best[0]:
            best = rec
    return best


def fit_star(q, n_shuffle=500, seed=20261225, do_refine=True, verbose=True):
    t = q["t"].to_numpy(float)
    v = q["v"].to_numpy(float)
    s = q["s"].to_numpy(float)
    n = len(t)
    tref = float(t.min())
    span = float(t.max() - t.min())
    w = 1.0 / s
    y = v * w
    chi2_const = float(y @ y - (y @ q0w(w)) ** 2)
    coeff_const = float((v / s**2).sum() / (1 / s**2).sum())
    # line & parabola
    tau = (t - tref) / span
    wl = 1.0 / s
    D1 = np.column_stack([wl, tau * wl])
    c1, *_ = np.linalg.lstsq(D1, y, rcond=None)
    r1 = y - D1 @ c1
    chi2_line = float(r1 @ r1)
    D2 = np.column_stack([wl, tau * wl, tau**2 * wl])
    c2, *_ = np.linalg.lstsq(D2, y, rcond=None)
    r2 = y - D2 @ c2
    chi2_par = float(r2 @ r2)

    best, top, chi2_const2, chi2_par2, nf = best_stretched_grid(t, v, s, tref, span)
    chi2_orbit_grid = best[0]
    orbit = None
    if do_refine:
        orbit = refine_orbit(t, v, s, best, tref, span)
        chi2_orbit = orbit["chi2"]
    else:
        orbit = dict(chi2=best[0], P=best[1], e=best[2], p0=best[3])
        chi2_orbit = best[0]
    circ = circular_grid(t, v, s, tref, span)
    if verbose:
        print(f"  grid best chi2={chi2_orbit_grid:.2f} P={best[1]:.2f} e={best[2]:.2f} p0={best[3]:.4f}; "
              f"refined chi2={chi2_orbit:.2f} P={orbit['P']:.2f} e={orbit['e']:.3f} p0={orbit['p0']:.4f}", flush=True)
        print(f"  chi2 const={chi2_const:.1f} line={chi2_line:.1f} par={chi2_par:.1f} circ={circ[0]:.1f} "
              f"orbit={chi2_orbit:.1f} dchi2_vs_par={chi2_par - chi2_orbit:.1f}", flush=True)

    # 500 shuffles: shuffle v among times, redo parabola and stretched grid (+refine if do_refine)
    rng = np.random.default_rng(seed)
    dchi2_s = np.empty(n_shuffle)
    dchi2_circ_s = np.empty(n_shuffle)
    shuf_bestP = np.empty(n_shuffle)
    for k in range(n_shuffle):
        vp = v[rng.permutation(n)]
        yp = vp * w
        c1s, *_ = np.linalg.lstsq(D1, yp, rcond=None)
        r1s = yp - D1 @ c1s
        c2s, *_ = np.linalg.lstsq(D2, yp, rcond=None)
        r2s = yp - D2 @ c2s
        chi2_par_s = float(r2s @ r2s)
        bs, _, _, _, _ = best_stretched_grid(t, vp, s, tref, span)
        if do_refine:
            ob = refine_orbit(t, vp, s, bs, tref, span)
            chi2_o_s = ob["chi2"]
        else:
            chi2_o_s = bs[0]
        cs = circular_grid(t, vp, s, tref, span)
        dchi2_s[k] = chi2_par_s - chi2_o_s
        dchi2_circ_s[k] = chi2_par_s - cs[0]
        shuf_bestP[k] = (ob["P"] if do_refine else bs[1])
        if verbose and (k + 1) % 50 == 0:
            print(f"    shuffle {k+1}/{n_shuffle} elapsed {time.time()-T0:.0f}s", flush=True)

    dchi2_obs = chi2_par - chi2_orbit
    dchi2_circ_obs = chi2_par - circ[0]
    p_par = (1 + int((dchi2_s >= dchi2_obs - 1e-9).sum())) / (1 + n_shuffle)
    p_circ = (1 + int((dchi2_circ_s >= dchi2_circ_obs - 1e-9).sum())) / (1 + n_shuffle)

    # approximate errors on P from local profile: sample grid around refined P at fixed refined e,p0
    # (not used as an official uncertainty if multi-modal; report the best-2nd distinct gap instead)
    out = dict(
        tic=None, gaia=None, n_visits=int(len(q)), n_valid=int(len(q)),
        t_first=float(t.min()), t_last=float(t.max()), span_d=float(span),
        tref_btjd=float(tref - 1802.5),
        rv_min=float(v.min()), rv_max=float(v.max()), rv_rms=float(v.std()),
        med_err=float(np.median(s)),
        gamma_const=coeff_const,
        chi2_const=float(chi2_const), chi2_line=float(chi2_line), chi2_par=float(chi2_par),
        rms_const=float(np.std(v)),
        gamma=orbit.get("gamma", np.nan), A=orbit.get("A", np.nan), B=orbit.get("B", np.nan),
        P=orbit["P"], e=orbit["e"], p0=orbit["p0"],
        P_grid=float(best[1]), e_grid=float(best[2]), p0_grid=float(best[3]),
        chi2_orbit=float(chi2_orbit),
        dchi2_const=float(chi2_const - chi2_orbit),
        dchi2_line=float(chi2_line - chi2_orbit),
        dchi2_par=float(dchi2_obs),
        dbic_par=float(dchi2_obs - 3 * np.log(n)),
        dbic_line=float((chi2_line - chi2_orbit) - 2 * np.log(n)),
        circ_P=float(circ[1]), circ_chi2=float(circ[0]),
        dchi2_circ=float(dchi2_circ_obs),
        p_shuffle_par=float(p_par), n_shuf=int(n_shuffle),
        p_shuffle_circ=float(p_circ),
        shuf_dchi2_med=float(np.median(dchi2_s)) if n_shuffle else float("nan"),
        shuf_dchi2_p95=float(np.percentile(dchi2_s, 95)) if n_shuffle else float("nan"),
        shuf_dchi2_max=float(np.max(dchi2_s)) if n_shuffle else float("nan"),
        shuf_circ_med=float(np.median(dchi2_circ_s)) if n_shuffle else float("nan"),
        shuf_circ_p95=float(np.percentile(dchi2_circ_s, 95)) if n_shuffle else float("nan"),
        n_shuf_ge=int((dchi2_s >= dchi2_obs - 1e-9).sum()),
    )
    # K from A,B
    e = orbit["e"]
    A, B = orbit.get("A", np.nan), orbit.get("B", np.nan)
    if np.isfinite(A) and np.isfinite(B):
        K = float(np.sqrt(A**2 + B**2 / (1 - e**2)))
        # fitted curve over observed span
        M = 2 * np.pi * ((t - tref) / orbit["P"] - orbit["p0"])
        E = kepler_E(M, e)
        den = 1 - e * np.cos(E)
        C = np.cos(E) / den
        S = np.sin(E) / den
        curve = orbit["gamma"] + A * C + B * S
        out.update(K_kms=K, swing_pp_kms=float(curve.max() - curve.min()),
                   rms_orbit=float(np.std(v - curve)))
    else:
        out.update(K_kms=np.nan, swing_pp_kms=np.nan, rms_orbit=np.nan)
    out["chi2_red_const"] = out["chi2_const"] / max(n - 1, 1)
    out["chi2_red_line"] = out["chi2_line"] / max(n - 2, 1)
    out["chi2_red_par"] = out["chi2_par"] / max(n - 3, 1)
    out["chi2_red_orbit"] = out["chi2_orbit"] / max(n - 6, 1)
    out["date_peri_btjd"] = float(tref - 1802.5 + orbit["p0"] * orbit["P"])
    return out, orbit, best, top


def q0w(w):
    return w / np.linalg.norm(w)


T0 = time.time()


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else NINE
    rows = []
    for tic in only:
        print(f"=== {tic} ===", flush=True)
        q = load_rv(tic)
        st = time.time()
        out, orbit, best, top = fit_star(q, n_shuffle=500, seed=20261225 + int(tic), do_refine=True)
        out["tic"] = tic
        out["gaia"] = GAIA[tic]
        out["elapsed_s"] = round(time.time() - st, 1)
        rows.append(out)
        # save after every star
        df = pd.DataFrame(rows)
        df.to_csv(OUT, index=False)
        print("  saved", OUT.name, "rows", len(df), "elapsed", round(time.time() - st, 1), flush=True)
        np.save(TEAM / f"speeds9_shuf_{tic}.npy", np.array([0]))  # placeholder (not used)
    print("all done", flush=True)


if __name__ == "__main__":
    main()
