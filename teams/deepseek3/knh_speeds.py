"""Gaia DR4 speeds alone for the eight new hidden-star targets (job 29-ds-c).

Model: gamma + inner-binary Fourier harmonics (chosen by BIC) + stretched
Keplerian outer RV.  Search P 300-6000 d, e 0-0.85, phase, with linear
gamma/A/B.  Saves knh_speeds.csv and per-star details.
"""
from __future__ import annotations

import pathlib
import time

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
GAIA = CACHE / "gaia"
TARGETS = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str, "gaia_id": str, "GAIA": str})
P_IN = dict(zip(TARGETS.ID, TARGETS.P_in.astype(float)))

PGRID = 1.0 / np.linspace(1.0 / 20000.0, 1.0 / 300.0, 70)  # uniform in frequency
EGRID = np.linspace(0.0, 0.85, 9)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)


def kepler_E(M, e, niter=18):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(niter):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-11:
            break
    return E


def inner_design(t, P_in, K):
    cols = []
    for k in range(1, K + 1):
        ph = 2 * np.pi * k * t / P_in
        cols += [np.cos(ph), np.sin(ph)]
    return cols


def design_null(t, P_in, K, poly=0):
    cols = [np.ones(len(t))]
    cols += inner_design(t, P_in, K)
    if poly >= 1:
        tau = (t - t.mean()) / (t.max() - t.min())
        for p in range(1, poly + 1):
            cols.append(tau**p)
    return np.column_stack(cols)


def wls_chi2(D, v, s):
    w = 1.0 / s
    co, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
    r = (v - D @ co) * w
    return float(r @ r), co, r


def null_bic_scan(t, v, s, P_in):
    out = []
    for K in range(0, 6):
        for poly in (0, 1, 2):
            D = design_null(t, P_in, K, poly)
            c2, _, _ = wls_chi2(D, v, s)
            n = len(t)
            kpar = D.shape[1]
            out.append(dict(K=K, poly=poly, chi2=c2, k=kpar,
                            bic=c2 + kpar * np.log(n)))
    return pd.DataFrame(out)


def orbit_terms(t, P, e, phi):
    M = 2 * np.pi * t / P + phi
    E = kepler_E(M, e)
    den = 1.0 - e * np.cos(E)
    return np.cos(E) / den, np.sin(E) / den


def grid_search(t, v, s, Nnull):
    """Weighted chi2 for every P,e,phi; Nnull already includes constant/harmonics."""
    w = 1.0 / s
    Q, _ = np.linalg.qr(Nnull * w[:, None])
    y = v * w
    yp = y - Q @ (Q.T @ y)
    sser = float(yp @ yp)
    out = np.empty((len(PGRID), len(EGRID), len(PHIGRID)))
    for ip, P in enumerate(PGRID):
        t0 = 2 * np.pi * t / P
        for ie, e in enumerate(EGRID):
            M = t0[None, None, :] + PHIGRID[:, None, None]  # (nphi,1,N)
            E = kepler_E(M, e)
            den = 1.0 - e * np.cos(E)
            C = (np.cos(E) / den) * w[None, None, :]
            S = (np.sin(E) / den) * w[None, None, :]
            # project out nuisance (nphi,1,N)
            C = C.squeeze(1)
            S = S.squeeze(1)
            C -= (C @ Q) @ Q.T
            S -= (S @ Q) @ Q.T
            cc = np.einsum("ij,ij->i", C, C)
            ss = np.einsum("ij,ij->i", S, S)
            cs = np.einsum("ij,ij->i", C, S)
            det = cc * ss - cs * cs
            vc = C @ yp
            vs = S @ yp
            with np.errstate(divide="ignore", invalid="ignore"):
                chi2 = sser - (ss * vc * vc - 2 * cs * vc * vs + cc * vs * vs) / det
            chi2[~np.isfinite(chi2)] = sser
            out[ip, ie] = chi2
    return out, sser


def refine(t, v, s, Nnull, P0, e0, phi0):
    """Full least squares with linear coefficients: [logP, e, phi, lin...]."""
    n = len(t)
    w = 1.0 / s
    Q, _ = np.linalg.qr(Nnull * w[:, None])
    y = v * w
    yp = y - Q @ (Q.T @ y)

    def solve_lin(P, e, phi):
        C, S = orbit_terms(t, P, e, phi)
        Cw = C * w
        Sw = S * w
        Cp = Cw - Q @ (Q.T @ Cw)
        Sp = Sw - Q @ (Q.T @ Sw)
        D = np.column_stack([Cp, Sp])
        co, *_ = np.linalg.lstsq(D, yp, rcond=None)
        r = yp - D @ co
        return r, co

    def resid3(x):
        P, e, phi = np.exp(x[0]), x[1], x[2]
        r, _ = solve_lin(P, e, phi)
        return r

    x0 = np.array([np.log(P0), e0, phi0])
    lo = [np.log(300.0), 0.0, phi0 - np.pi]
    hi = [np.log(20000.0), 0.85, phi0 + np.pi]
    try:
        sol = least_squares(resid3, x0, bounds=(lo, hi), max_nfev=400,
                            xtol=1e-12, ftol=1e-12, gtol=1e-12)
    except Exception as ex:
        return None
    P, e, phi = float(np.exp(sol.x[0])), float(sol.x[1]), float(sol.x[2])
    r, co = solve_lin(P, e, phi)
    chi2 = float(r @ r)
    # cov of nonlinear params: use jacobian of residual wrt (P,e,phi)
    # finite differences (step relative)
    def r3(P_, e_, phi_):
        rr, _ = solve_lin(P_, e_, phi_)
        return rr
    r0 = r3(P, e, phi)
    J = np.empty((n, 3))
    for j, (h, val) in enumerate([(1e-5 * P, P), (1e-5, e), (1e-5, phi)]):
        plus = r3(val + h, e, phi) if j == 0 else (r3(P, val + h, phi) if j == 1 else r3(P, e, val + h))
        minus = r3(val - h, e, phi) if j == 0 else (r3(P, val - h, phi) if j == 1 else r3(P, e, val - h))
        J[:, j] = (plus - minus) / (2 * h)
    dof = max(1, n - Nnull.shape[1] - 2 - 3)
    chi2red = chi2 / dof
    try:
        cov = np.linalg.inv(J.T @ J) * max(1.0, chi2red)
        err = np.sqrt(np.maximum(np.diag(cov), 0))
    except Exception:
        err = np.full(3, np.nan)
    # amplitudes and K: C=cosE/den, S=sinE/den; RV = A C + B S
    A, B = float(co[0]), float(co[1])
    K = float(np.sqrt(A * A + B * B))  # for this representation K = sqrt(A^2+B^2)
    tmean = t.mean()
    # periastron M=0: phi = -2pi t/P at M=0 -> t = -phi P/(2pil)
    tperi0 = -phi * P / (2 * np.pi)
    tperi = tperi0 + np.round((tmean - tperi0) / P) * P
    return dict(chi2=chi2, P=P, e=e, phi=float(np.mod(phi, 2 * np.pi)),
                P_err=float(err[0]), e_err=float(err[1]), phi_err=float(err[2]),
                chi2red=chi2red, K_kms=K, A=A, B=B, t_peri=float(tperi),
                success=bool(sol.success), nfev=int(sol.nfev))


def fit_one(tic, nstart=8, verbose=True):
    d = pd.read_csv(GAIA / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m].copy()
    t = q["obs_time_rv"].to_numpy(float) - 1802.5  # BTJD
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    P_in = P_IN[tic]
    order = np.argsort(t)
    t, v, s = t[order], v[order], s[order]
    n = len(t)
    tab = null_bic_scan(t, v, s, P_in)
    # Choose the inner-binary harmonic count from the constant + harmonics
    # model (no polynomial).  The line/parabola comparisons below are only
    # baselines for the outer-orbit test, they are not part of the model.
    tab0 = tab[tab.poly == 0].sort_values("bic")
    bestnull = tab0.iloc[0]
    Ksel, polysel = int(bestnull.K), 0
    if verbose:
        print(f"TIC {tic}: N={n} span={t.max()-t.min():.1f} d P_in={P_in:.6f}; "
              f"best null K={Ksel} poly={polysel} chi2={bestnull.chi2:.1f} "
              f"bic={bestnull.bic:.1f}", flush=True)
        print(tab.sort_values("bic").head(6).to_string(index=False), flush=True)
    Nnull = design_null(t, P_in, Ksel, 0)  # constant + inner harmonics
    # flat / line / parabola baselines with the same inner harmonics
    Nflat = design_null(t, P_in, Ksel, 0)
    c2flat, _, _ = wls_chi2(Nflat, v, s)
    c2line, _, _ = wls_chi2(design_null(t, P_in, Ksel, 1), v, s)
    c2par, _, _ = wls_chi2(design_null(t, P_in, Ksel, 2), v, s)
    grid, sser = grid_search(t, v, s, Nnull)
    # top starts: distinct periods separated by >10% in P
    flat = grid.ravel()
    order = np.argsort(flat)
    starts = []
    for idx in order[:3000]:
        ip, ie, iph = np.unravel_index(idx, grid.shape)
        P = PGRID[ip]
        if any(abs(np.log(P / s0[0])) < 0.10 for s0 in starts):
            continue
        starts.append((P, EGRID[ie], PHIGRID[iph], flat[idx]))
        if len(starts) >= nstart:
            break
    refs = []
    for P0, e0, ph0, cg in starts:
        r = refine(t, v, s, Nnull, P0, e0, ph0)
        if r is not None:
            refs.append(r)
    refs = sorted([r for r in refs if r is not None], key=lambda r: r["chi2"])
    best = refs[0]
    alt = None
    for r in refs[1:]:
        if abs(np.log(r["P"] / best["P"])) > 0.10:
            alt = r
            break
    if verbose:
        print("  best P=%.2f e=%.3f phi=%.4f chi2=%.1f (grid %.1f) dchi2 vs flat=%.1f vs par=%.1f"
              % (best["P"], best["e"], best["phi"], best["chi2"], grid.min(),
                 c2flat - best["chi2"], c2par - best["chi2"]), flush=True)
        if alt:
            print("  alt P=%.2f e=%.3f chi2=%.1f dchi2=%.1f"
                  % (alt["P"], alt["e"], alt["chi2"], alt["chi2"] - best["chi2"]), flush=True)
    row = dict(
        tic=tic, n_visits=n, span_d=float(t.max() - t.min()),
        t_first=float(t.min()), t_last=float(t.max()),
        P_in=P_in, K_inner=Ksel, poly_null=polysel,
        chi2_flat=c2flat, chi2_line=c2line, chi2_par=c2par,
        chi2_orbit=best["chi2"],
        dchi2_flat=float(c2flat - best["chi2"]),
        dchi2_par=float(c2par - best["chi2"]),
        dBIC_flat=float(c2flat - best["chi2"] - 5 * np.log(n)),
        dBIC_par=float(c2par - best["chi2"] - 3 * np.log(n)),
        P=best["P"], P_err=best["P_err"], e=best["e"], e_err=best["e_err"],
        phi=best["phi"], phi_err=best["phi_err"], t_peri=best["t_peri"],
        K_kms=best["K_kms"], A=best["A"], B=best["B"], chi2red=best["chi2red"],
        alt_P=alt["P"] if alt else np.nan, alt_e=alt["e"] if alt else np.nan,
        alt_chi2=alt["chi2"] if alt else np.nan,
        alt_dchi2=(alt["chi2"] - best["chi2"]) if alt else np.nan,
        alt_phi=alt["phi"] if alt else np.nan,
    )
    return row, refs, tab, t, v, s


if __name__ == "__main__":
    rows = []
    out = TEAM / "knh_speeds.csv"
    order = ["390299306"] + [t for t in TARGETS.ID if t != "390299306"]
    for tic in order:
        t0 = time.time()
        row, refs, tab, t, v, s = fit_one(tic)
        rows.append(row)
        pd.DataFrame(rows).to_csv(out, index=False)
        print("  saved", tic, round(time.time() - t0, 1), "s", flush=True)
    print(pd.DataFrame(rows)[["tic", "P", "P_err", "e", "K_kms", "dchi2_par",
                               "alt_P", "alt_e", "alt_dchi2"]].to_string(index=False))
