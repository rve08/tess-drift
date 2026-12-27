"""Job 30-ds3-a: Gaia single-speed period search for TIC 376904498.

Implements the pre-registered rule in rule_376904498.md:
  * inner binary at P_in=0.2785404606517833 d: weighted Fourier basis
    constant + sin/cos(k=1,2,3);
  * outer circular RV at each trial P: sin/cos(2 pi t/P), linear;
  * 50-1000 d periodogram, 4000 frequencies;
  * 1000 standardized-residual permutations at the fixed visit times;
  * eccentric Keplerian refinement at the distinct peaks and at 180.29 d.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.signal import find_peaks

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "tightest" / "gaia"
P_IN = 0.2785404606517833
P_CLAIM = 180.29
NHARM = 3
NGRID = 4000
NFAKE = 1000
SEED = 376904498


def inner_basis(t, p=P_IN, nharm=NHARM):
    cols = [np.ones_like(t)]
    for k in range(1, nharm + 1):
        ph = 2 * np.pi * k * t / p
        cols += [np.cos(ph), np.sin(ph)]
    return np.array(cols).T


def kepler_E(M, e):
    """Eccentric anomaly, Newton iteration, vectorised."""
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(60):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    return E


def ecc_basis(t, P, e, M0):
    M = 2 * np.pi * t / P + M0
    E = kepler_E(M, e)
    ce = np.cos(E)
    se = np.sin(E)
    denom = 1 - e * ce
    cnu = (ce - e) / denom
    snu = np.sqrt(1 - e * e) * se / denom
    return cnu, snu


def chi2_profile(A, yw, extra_cols=None):
    """Weighted chi2 with linear coefficients; A is already divided by sigma."""
    X = A if extra_cols is None else np.column_stack([A, extra_cols])
    coef, *_ = np.linalg.lstsq(X, yw, rcond=None)
    r = yw - X @ coef
    return float(r @ r), coef, r


def scan_circular(t, y, sig, freqs):
    """Return Delta-chi2 of x_inner + (cos,sin) at each frequency."""
    A = inner_basis(t) / sig[:, None]
    yw = y / sig
    # residualise y on inner basis
    PA = A @ np.linalg.pinv(A)
    yres = yw - PA @ yw
    # residualised outer columns
    ph = 2 * np.pi * freqs[:, None] * t[None, :]
    Bc = np.cos(ph) / sig[None, :]
    Bs = np.sin(ph) / sig[None, :]
    Bcp = Bc - Bc @ PA.T
    Bsp = Bs - Bs @ PA.T
    Scc = np.sum(Bcp * Bcp, axis=1)
    Sss = np.sum(Bsp * Bsp, axis=1)
    Scs = np.sum(Bcp * Bsp, axis=1)
    zc = Bcp @ yres
    zs = Bsp @ yres
    det = Scc * Sss - Scs * Scs
    dchi2 = (Sss * zc * zc + Scc * zs * zs - 2 * Scs * zc * zs) / det
    return dchi2, PA, yres, (Bcp, Bsp, Scc, Sss, Scs, det)


def evaluate_at_P(t, y, sig, P):
    A = inner_basis(t) / sig[:, None]
    yw = y / sig
    chi20, c0, r0 = chi2_profile(A, yw)
    ph = 2 * np.pi * t / P
    extra = np.column_stack([np.cos(ph), np.sin(ph)]) / sig[:, None]
    chi2, coef, r = chi2_profile(A, yw, extra)
    return chi20 - chi2, coef[-2:]


def fit_ecc(t, y, sig, P0, e0=0.2, M00=0.0, fix_P=False):
    A = inner_basis(t) / sig[:, None]
    yw = y / sig
    chi20, _, _ = chi2_profile(A, yw)

    def resid(theta):
        if fix_P:
            e, M0 = theta
            P = P0
        else:
            P, e, M0 = np.exp(theta[0]), theta[1], theta[2]
        cnu, snu = ecc_basis(t, P, e, M0)
        X = np.column_stack([A, cnu / sig, snu / sig])
        coef, *_ = np.linalg.lstsq(X, yw, rcond=None)
        return yw - X @ coef

    if fix_P:
        x0 = [min(e0, 0.8), M00]
        lo, hi = [0.0, -20.0], [0.95, 20.0]
    else:
        x0 = [np.log(P0), min(e0, 0.8), M00]
        lo, hi = [np.log(P0 * 0.97), 0.0, -20.0], [np.log(P0 * 1.03), 0.95, 20.0]
    res = least_squares(resid, x0, bounds=(lo, hi), max_nfev=400, diff_step=1e-5)
    if fix_P:
        e, M0 = res.x
        P = P0
    else:
        P, e, M0 = np.exp(res.x[0]), res.x[1], res.x[2]
    r = res.fun
    chi2 = float(r @ r)
    return dict(P=P, e=e, M0=M0, chi2=chi2, dchi2=chi20 - chi2, success=res.success)


def grid_ecc(t, y, sig, P, e_grid=None, M_grid=48, fix_P=True):
    """Best eccentric profile fit on a grid (for starting values)."""
    if e_grid is None:
        e_grid = np.linspace(0.0, 0.9, 19)
    A = inner_basis(t) / sig[:, None]
    yw = y / sig
    chi20, _, _ = chi2_profile(A, yw)
    best = (np.inf, None)
    M0s = np.linspace(0, 2 * np.pi, M_grid, endpoint=False)
    for e in e_grid:
        for M0 in M0s:
            cnu, snu = ecc_basis(t, P, e, M0)
            extra = np.column_stack([cnu / sig, snu / sig])
            chi2, _, _ = chi2_profile(A, yw, extra)
            if chi2 < best[0]:
                best = (chi2, (e, M0))
    return dict(P=P, e=best[1][0], M0=best[1][1], chi2=best[0], dchi2=chi20 - best[0])


def main():
    d = pd.read_csv(GAIA / "RVS_SINGLE.csv")
    d = d[d["rv_validity_flag"].astype(str).str.lower() == "true"].copy()
    d = d[np.isfinite(d["radial_velocity"]) & (d["radial_velocity_error"] > 0)].sort_values("obs_time_rv")
    t = (d["obs_time_rv"] - 1802.5).to_numpy(float)
    y = d["radial_velocity"].to_numpy(float)
    sig = d["radial_velocity_error"].to_numpy(float)
    n = len(t)
    print("n", n, "baseline", t.max() - t.min(), "rms", y.std(), "median err", np.median(sig), flush=True)

    # inner-only model diagnostics: how many harmonics are needed?
    A = inner_basis(t) / sig[:, None]
    yw = y / sig
    print("inner-model chi2 by harmonics:")
    for nh in range(1, 5):
        Ah = inner_basis(t, nharm=nh) / sig[:, None]
        chi2, coef, r = chi2_profile(Ah, yw)
        print(f"  nh={nh} ncols={Ah.shape[1]} chi2={chi2:.2f} dof={n - Ah.shape[1]} chi2red={chi2 / (n - Ah.shape[1]):.2f}")
    chi20, coef0, r0 = chi2_profile(A, yw)
    print("chosen inner chi2", chi20, "dof", n - A.shape[1], "chi2red", chi20 / (n - A.shape[1]), flush=True)

    # grid 50..1000 d, uniform in frequency
    fmin, fmax = 1.0 / 1000.0, 1.0 / 50.0
    freqs = np.linspace(fmin, fmax, NGRID)
    periods = 1.0 / freqs
    dchi2, PA, yres, pre = scan_circular(t, y, sig, freqs)
    np.savez(TEAM / "cache" / "tightest" / "speeds_scan.npz", freqs=freqs, periods=periods, dchi2=dchi2, t=t, y=y, sig=sig)
    print("scan max", dchi2.max(), "at P", periods[np.argmax(dchi2)], flush=True)

    # distinct peaks >= 8, merged within 15% in period
    pk, props = find_peaks(dchi2, height=8.0, prominence=1.0)
    order = pk[np.argsort(dchi2[pk])[::-1]]
    merged = []
    for i in order:
        P = periods[i]
        if all(abs(P - m["P_best"]) / m["P_best"] > 0.15 for m in merged):
            merged.append(
                dict(
                    P_best=float(P),
                    dchi2_circ=float(dchi2[i]),
                    freq=float(freqs[i]),
                    index=int(i),
                )
            )
    print("top distinct peaks:", [(round(m["P_best"], 2), round(m["dchi2_circ"], 2)) for m in merged[:20]], flush=True)

    # exact evaluations at peaks and at the claim period
    at_claim, coef_claim = evaluate_at_P(t, y, sig, P_CLAIM)
    print("circular dchi2 at 180.29:", at_claim, coef_claim, flush=True)

    # eccentric refinement at top peaks (up to 8) and at the claim period
    ecc_rows = []
    peaks_for_ecc = merged[:8] + [dict(P_best=P_CLAIM, dchi2_circ=at_claim, freq=1 / P_CLAIM, index=-1)]
    for m in peaks_for_ecc:
        P = m["P_best"]
        g = grid_ecc(t, y, sig, P, M_grid=48)
        f = fit_ecc(t, y, sig, P, g["e"], g["M0"], fix_P=True)
        ecc_rows.append(dict(P_round=round(P, 6), P_grid_circ=m["dchi2_circ"], dchi2_circ=m["dchi2_circ"], **{k: f[k] for k in ("P", "e", "M0", "chi2", "dchi2")}))
        print(f"ecc at P={P:.4f}: e={f['e']:.4f} M0={f['M0']:.3f} dchi2={f['dchi2']:.2f} (circ {m['dchi2_circ']:.2f})", flush=True)
    ecc_df = pd.DataFrame(ecc_rows)
    ecc_df.to_csv(TEAM / "tightest_top.csv", index=False)

    # save the full circular periodogram
    pd.DataFrame(dict(P_d=periods, freq=1 / periods, dchi2_circ=dchi2)).to_csv(TEAM / "tightest_speeds.csv", index=False)

    # ----- 1000 standardized-residual permutation fakes -----
    rng = np.random.default_rng(SEED)
    resid = yw - A @ coef0  # weighted residual vector, orthogonal to A
    # precompute residualised outer design pieces
    Bcp, Bsp, Scc, Sss, Scs, det = pre
    R = np.empty((n, NFAKE))
    for k in range(NFAKE):
        R[:, k] = rng.permutation(resid)
    Zc = Bcp @ R  # G x NFAKE
    Zs = Bsp @ R
    D = (Sss[:, None] * Zc * Zc + Scc[:, None] * Zs * Zs - 2 * Scs[:, None] * Zc * Zs) / det[:, None]
    fake_max = D.max(axis=0)
    fake_best_P = periods[D.argmax(axis=0)]
    pval = float(np.mean(fake_max >= dchi2.max()))
    print("fakes: max real", dchi2.max(), "fake median/p95/max", np.median(fake_max), np.percentile(fake_max, 95), fake_max.max(), "p", pval, flush=True)
    print("fake best-P quantiles", np.percentile(fake_best_P, [5, 25, 50, 75, 95]), flush=True)
    # nearest-fake-best-period counts near 180 d
    near180 = np.mean(np.abs(fake_best_P - 180.0) / 180.0 < 0.1)
    print("share of fake best periods within 10% of 180 d:", near180, flush=True)
    # how many fakes peak above the real dchi2 at 180.29?
    i180 = np.argmin(np.abs(periods - P_CLAIM))
    d180 = dchi2[i180]
    fake_at180 = D[i180]
    print("dchi2 at nearest grid P", periods[i180], d180, "fakes >= that", float(np.mean(fake_at180 >= d180)), "max", fake_at180.max(), flush=True)
    pd.DataFrame(
        dict(
            fake=np.arange(NFAKE),
            max_dchi2=fake_max,
            best_P_d=fake_best_P,
            dchi2_at_180=d180 * 0 + fake_at180,
        )
    ).to_csv(TEAM / "tightest_fakes.csv", index=False)

    # summaries
    summary = dict(
        n=n, baseline_d=float(t.max() - t.min()), rms=float(y.std()), median_err=float(np.median(sig)),
        chi2_inner=chi20, dof_inner=int(n - A.shape[1]),
        dchi2_max=float(dchi2.max()), P_best=float(periods[np.argmax(dchi2)]),
        dchi2_180=float(d180), P_grid_180=float(periods[i180]),
        fake_median_max=float(np.median(fake_max)), fake_p95=float(np.percentile(fake_max, 95)),
        fake_max=float(fake_max.max()), p=pval,
    )
    pd.DataFrame([summary]).to_csv(TEAM / "tightest_speeds_summary.csv", index=False)
    print(summary, flush=True)


if __name__ == "__main__":
    main()
