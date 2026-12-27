"""Job 30-ds3-a: Gaia single-position (EPOCH_ASTROMETRY) period search for TIC 376904498.

Parse per-transit along-scan centroids (used_by_agis_al CCDs, CCD 0 dropped,
robust mean) following the group's deepseek2/epoch_astrometry.py conventions.
Null: position + proper motion + parallax. Trial: add four linear
Thiele-Innes columns for a circular outer orbit; 50-1000 d, 4000
frequencies; 1000 standardized-residual permutations.
"""
from __future__ import annotations

import csv
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.signal import find_peaks

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "tightest" / "gaia"
NGRID = 4000
NFAKE = 1000
SEED = 376904498


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def load(path, drop_first=True):
    V = []
    skipped = []
    with open(path, newline="", encoding="utf-8") as fh:
        for irow, r in enumerate(csv.DictReader(fh)):
            if not r["parallax_factor_al"].strip():
                skipped.append((irow, "no parallax_factor"))
                continue
            t = arr(r["obs_time_tcb"])
            psi = arr(r["scan_pos_angle"])
            w = arr(r["centroid_pos_al"])
            e = arr(r["centroid_pos_error_al"])
            u = arr(r["used_by_agis_al"])
            pf = float(r["parallax_factor_al"])
            k = [
                i
                for i in range(len(t))
                if (i > 0 if drop_first else True)
                and u[i].lower() in ("true", "1", "t")
                and w[i].lower() not in ("nan", "null", "")
                and e[i].lower() not in ("nan", "null", "")
            ]
            if len(k) < 3:
                skipped.append((irow, f"only {len(k)} good CCDs"))
                continue
            ww = np.array([float(w[i]) for i in k])
            ee = np.array([float(e[i]) for i in k])
            med = np.median(ww)
            mad = 1.48 * np.median(np.abs(ww - med))
            g = np.abs(ww - med) < 5 * max(0.05, mad)
            tmid = np.mean([int(t[i]) for i in k]) / 86400e9 - 1802.5 + float(r["obs_time_bary_corr"]) / 86400e9
            V.append(
                dict(
                    t=tmid,
                    psi=np.radians(float(psi[k[0]])),
                    pf=pf,
                    w=ww[g].mean(),
                    e=max(0.05, ww[g].std() / np.sqrt(g.sum())),
                    e_raw=float(np.sqrt(1 / np.sum(1 / ee[g] ** 2))),
                    nccd=int(g.sum()),
                    multipeak="t" in r["multipeak"].lower(),
                )
            )
    V.sort(key=lambda z: z["t"])
    return V, skipped


def design_null(t, psi, pf, poly=1, tmid=None, scale=365.25):
    if tmid is None:
        tmid = np.mean(t)
    y = (t - tmid) / scale
    s, c = np.sin(psi), np.cos(psi)
    cols = [s, c, pf]
    for k in range(1, poly + 1):
        cols += [y**k * s, y**k * c]
    return np.array(cols).T


def design_orb_orbit(t, psi, P, e=None, M0=None):
    """Return 4 columns for a circular (or eccentric, with cos/sin nu) outer orbit."""
    s, c = np.sin(psi), np.cos(psi)
    ph = 2 * np.pi * t / P
    if e is None or e == 0:
        x, z = np.cos(ph), np.sin(ph)
    else:
        M = ph + M0
        E = M.copy()
        for _ in range(50):
            dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
            E = E - dE
        ce, se = np.cos(E), np.sin(E)
        den = 1 - e * ce
        x = (ce - e) / den
        z = np.sqrt(1 - e * e) * se / den
    return np.column_stack([x * c, x * s, z * c, z * s])


def design_orb_ecc(t, psi, P, e, M0):
    """Eccentric Keplerian: 4 Thiele-Innes columns (same as deepseek2 code, circular geometry replaced by Kepler x,z)."""
    return design_orb_orbit(t, psi, P, e=e, M0=M0)


def fit_linear(X, y, sig):
    A = X / sig[:, None]
    q, *_ = np.linalg.lstsq(A, y / sig, rcond=None)
    r = y - X @ q
    return q, r, float(np.sum((r / sig) ** 2))


def main():
    V, skipped = load(GAIA / "ASTROMETRY.csv")
    print("transits", len(V), "skipped", skipped, flush=True)
    t = np.array([v["t"] for v in V])
    psi = np.array([v["psi"] for v in V])
    pf = np.array([v["pf"] for v in V])
    w = np.array([v["w"] for v in V])
    sig = np.array([v["e"] for v in V])
    print("time range", t.min(), t.max(), "span", t.max() - t.min(), "median err", np.median(sig), "rms w", w.std(), flush=True)
    print("multipeak", sum(v["multipeak"] for v in V), "nccd min/median/max", min(v["nccd"] for v in V), np.median([v["nccd"] for v in V]), max(v["nccd"] for v in V), flush=True)

    X0 = design_null(t, psi, pf, poly=1)
    q0, r0, chi20 = fit_linear(X0, w, sig)
    print("null chi2", chi20, "dof", len(t) - X0.shape[1], "chi2red", chi20 / (len(t) - X0.shape[1]), flush=True)
    A0 = X0 / sig[:, None]
    ww = w / sig
    PA = A0 @ np.linalg.pinv(A0)
    wres = ww - PA @ ww

    fmin, fmax = 1 / 1000.0, 1 / 50.0
    freqs = np.linspace(fmin, fmax, NGRID)
    periods = 1.0 / freqs
    s, c = np.sin(psi), np.cos(psi)
    # vectorised over frequencies: outer design has 4 cols: x*c, x*s, z*c, z*s
    # for circular: x=cos(ph), z=sin(ph)
    # build B for all frequencies: shape G,n,4
    G = len(freqs)
    ph = 2 * np.pi * freqs[:, None] * t[None, :]
    cc = np.cos(ph)
    ss = np.sin(ph)
    B = np.empty((G, len(t), 4))
    B[:, :, 0] = cc * c[None, :]
    B[:, :, 1] = cc * s[None, :]
    B[:, :, 2] = ss * c[None, :]
    B[:, :, 3] = ss * s[None, :]
    B = B / sig[None, :, None]
    # residualise each of the 4 columns against the null design (PA is n x n)
    Bp = B - np.einsum("nm,gmj->gnj", PA, B)
    # normal equations 4x4 per frequency
    S = np.einsum("gni,gnj->gij", Bp, Bp)
    z = np.einsum("gni,n->gi", Bp, wres)
    Sinv = np.linalg.pinv(S)
    dchi2 = np.einsum("gi,gij,gj->g", z, Sinv, z)
    print("scan max", dchi2.max(), "at P", periods[np.argmax(dchi2)], "at 180.29 nearest", periods[np.argmin(abs(periods - 180.29))], dchi2[np.argmin(abs(periods - 180.29))], flush=True)
    np.savez(TEAM / "cache" / "tightest" / "astrometry_scan.npz", freqs=freqs, periods=periods, dchi2=dchi2, t=t, w=w, sig=sig)

    pk, _ = find_peaks(dchi2, height=8.0, prominence=1.0)
    order = pk[np.argsort(dchi2[pk])[::-1]]
    merged = []
    for i in order:
        P = periods[i]
        if all(abs(P - m["P_best"]) / m["P_best"] > 0.15 for m in merged):
            merged.append(dict(P_best=float(P), dchi2_circ=float(dchi2[i]), freq=float(freqs[i]), index=int(i)))
    print("top distinct peaks:", [(round(m["P_best"], 2), round(m["dchi2_circ"], 2)) for m in merged[:20]], flush=True)

    # 1000 fakes (permute standardized null residuals at the fixed times)
    rng = np.random.default_rng(SEED + 1)
    resid = r0 / sig  # standardized residuals of the null model
    R = np.empty((len(t), NFAKE))
    for k in range(NFAKE):
        R[:, k] = rng.permutation(resid)
    fake_max = np.empty(NFAKE)
    fake_best = np.empty(NFAKE)
    chunk = 400
    for k0 in range(0, NFAKE, chunk):
        k1 = min(NFAKE, k0 + chunk)
        Rc = R[:, k0:k1]
        zf = np.einsum("gni,nk->gik", Bp, Rc)
        q = np.einsum("gij,gjk->gik", Sinv, zf)
        d = np.einsum("gik,gik->gk", zf, q)
        fake_max[k0:k1] = d.max(axis=0)
        fake_best[k0:k1] = periods[d.argmax(axis=0)]
        print("fakes", k1, flush=True)
    pval = float(np.mean(fake_max >= dchi2.max()))
    print("fakes: real", dchi2.max(), "median/p95/max", np.median(fake_max), np.percentile(fake_max, 95), fake_max.max(), "p", pval, flush=True)
    pd.DataFrame(dict(fake=np.arange(NFAKE), max_dchi2=fake_max, best_P_d=fake_best)).to_csv(TEAM / "tightest_astro_fakes.csv", index=False)

    # eccentric refinement at the top peaks and at the claim period, with P free locally
    def fit_ecc_astro(P0, e0=0.2, M00=0.0, fix_P=True):
        def resids(theta):
            if fix_P:
                e, M0 = theta
                P = P0
            else:
                P, e, M0 = np.exp(theta[0]), theta[1], theta[2]
            X = np.column_stack([X0, design_orb_ecc(t, psi, P, e, M0)])
            q, r, ch = fit_linear(X, w, sig)
            return r / sig

        if fix_P:
            x0, lo, hi = [min(e0, 0.8), M00], [0.0, -20.0], [0.95, 20.0]
        else:
            x0, lo, hi = [np.log(P0), min(e0, 0.8), M00], [np.log(P0 * 0.97), 0.0, -20.0], [np.log(P0 * 1.03), 0.95, 20.0]
        rr = least_squares(resids, x0, bounds=(lo, hi), max_nfev=200, diff_step=1e-5)
        if fix_P:
            e, M0 = rr.x
            P = P0
        else:
            P, e, M0 = np.exp(rr.x[0]), rr.x[1], rr.x[2]
        chi2 = float(rr.fun @ rr.fun)
        return dict(P=P, e=e, M0=M0, chi2=chi2, dchi2=chi20 - chi2, success=rr.success)

    ecc_rows = []
    peaks_for_ecc = merged[:8] + [dict(P_best=180.29, dchi2_circ=float(dchi2[np.argmin(abs(periods - 180.29))]))]
    for m in peaks_for_ecc:
        P0 = m["P_best"]
        # grid e, M0 at fixed P0
        best = (np.inf, 0.0, 0.0)
        for e in np.linspace(0.0, 0.9, 19):
            for M0 in np.linspace(0, 2 * np.pi, 36, endpoint=False):
                X = np.column_stack([X0, design_orb_ecc(t, psi, P0, e, M0)])
                q, r, ch = fit_linear(X, w, sig)
                if ch < best[0]:
                    best = (ch, e, M0)
        f = fit_ecc_astro(P0, best[1], best[2], fix_P=True)
        ecc_rows.append(dict(P_round=round(P0, 6), dchi2_circ=m["dchi2_circ"], **{k: f[k] for k in ("P", "e", "M0", "chi2", "dchi2")}))
        print(f"astro ecc at P={P0:.4f}: e={f['e']:.3f} M0={f['M0']:.3f} dchi2={f['dchi2']:.2f} (circ {m['dchi2_circ']:.2f})", flush=True)
    pd.DataFrame(ecc_rows).to_csv(TEAM / "tightest_astro_top.csv", index=False)

    # full circular periodogram csv
    pd.DataFrame(dict(P_d=periods, freq=1 / periods, dchi2_circ=dchi2)).to_csv(TEAM / "tightest_astrometry.csv", index=False)

    summary = dict(
        n_transits=len(t), span_d=float(t.max() - t.min()), median_err_mas=float(np.median(sig)),
        chi2_null=float(chi20), dof_null=int(len(t) - X0.shape[1]),
        dchi2_max=float(dchi2.max()), P_best=float(periods[np.argmax(dchi2)]),
        dchi2_180=float(dchi2[np.argmin(abs(periods - 180.29))]),
        P_grid_180=float(periods[np.argmin(abs(periods - 180.29))]),
        fake_median_max=float(np.median(fake_max)), fake_p95=float(np.percentile(fake_max, 95)),
        fake_max=float(fake_max.max()), p=pval,
    )
    pd.DataFrame([summary]).to_csv(TEAM / "tightest_astrometry_summary.csv", index=False)
    print(summary, flush=True)


if __name__ == "__main__":
    main()
