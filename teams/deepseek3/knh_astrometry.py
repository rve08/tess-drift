"""Gaia epoch-astrometry (positions alone) orbit search for next-hidden targets.

Per star: along-scan centroid per transit, null = 5-param astrometry,
scan P = 300-20000 d with 4 circular Thiele-Innes columns, 1000
standardised-residual permutations, eccentric refinement at top peaks.
Saves knh_astro_summary.csv and per-star scan/fake tables.
"""
from __future__ import annotations

import csv
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
GAIA = CACHE / "gaia"
TGT = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
NGRID = 3000
NFAKE = 1000
FMIN, FMAX = 1.0 / 20000.0, 1.0 / 300.0


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def load(path):
    V = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as fh:
        for irow, r in enumerate(csv.DictReader(fh)):
            if not r["parallax_factor_al"].strip():
                skipped += 1
                continue
            t = arr(r["obs_time_tcb"])
            psi = arr(r["scan_pos_angle"])
            w = arr(r["centroid_pos_al"])
            e = arr(r["centroid_pos_error_al"])
            u = arr(r["used_by_agis_al"])
            pf = float(r["parallax_factor_al"])
            k = [i for i in range(len(t))
                 if i > 0 and u[i].lower() in ("true", "1", "t")
                 and w[i].lower() not in ("nan", "null", "")
                 and e[i].lower() not in ("nan", "null", "")]
            if len(k) < 3:
                skipped += 1
                continue
            ww = np.array([float(w[i]) for i in k])
            ee = np.array([float(e[i]) for i in k])
            med = np.median(ww)
            mad = 1.48 * np.median(np.abs(ww - med))
            g = np.abs(ww - med) < 5 * max(0.05, mad)
            tmid = np.mean([int(t[i]) for i in k]) / 86400e9 - 1802.5 + float(r["obs_time_bary_corr"]) / 86400e9
            V.append(dict(t=tmid, psi=np.radians(float(psi[k[0]])), pf=pf,
                          w=ww[g].mean(), e=max(0.05, ww[g].std() / np.sqrt(g.sum())),
                          nccd=int(g.sum())))
    V.sort(key=lambda z: z["t"])
    return V, skipped


def design_null(t, psi, pf, poly=1):
    tmid = np.mean(t)
    y = (t - tmid) / 365.25
    s, c = np.sin(psi), np.cos(psi)
    cols = [s, c, pf]
    for k in range(1, poly + 1):
        cols += [y**k * s, y**k * c]
    return np.column_stack(cols)


def design_orb_ecc(t, psi, P, e, M0):
    s, c = np.sin(psi), np.cos(psi)
    ph = 2 * np.pi * t / P
    if e is None or e == 0:
        x, z = np.cos(ph), np.sin(ph)
    else:
        M = ph + M0
        E = M.copy()
        for _ in range(60):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        ce, se = np.cos(E), np.sin(E)
        den = 1 - e * ce
        x = (ce - e) / den
        z = np.sqrt(1 - e * e) * se / den
    return np.column_stack([x * c, x * s, z * c, z * s])


def fit_linear(X, y, sig):
    A = X / sig[:, None]
    q, *_ = np.linalg.lstsq(A, y / sig, rcond=None)
    r = y - X @ q
    return q, r, float(np.sum((r / sig) ** 2))


def do_star(tic):
    V, skipped = load(GAIA / f"{tic}_ASTROMETRY.csv")
    print("\n===", tic, "transits", len(V), "skipped", skipped, flush=True)
    if len(V) < 15:
        print("too few transits", len(V), flush=True)
        return dict(tic=tic, n_transits=len(V), status="too few transits")
    t = np.array([v["t"] for v in V])
    psi = np.array([v["psi"] for v in V])
    pf = np.array([v["pf"] for v in V])
    w = np.array([v["w"] for v in V])
    sig = np.array([v["e"] for v in V])
    X0 = design_null(t, psi, pf, 1)
    q0, r0, chi20 = fit_linear(X0, w, sig)
    A0 = X0 / sig[:, None]
    ww = w / sig
    PA = A0 @ np.linalg.pinv(A0)
    wres = ww - PA @ ww
    freqs = np.linspace(FMIN, FMAX, NGRID)
    periods = 1.0 / freqs
    s, c = np.sin(psi), np.cos(psi)
    ph = 2 * np.pi * freqs[:, None] * t[None, :]
    cc, ss = np.cos(ph), np.sin(ph)
    B = np.empty((NGRID, len(t), 4))
    B[:, :, 0] = cc * c[None, :]
    B[:, :, 1] = cc * s[None, :]
    B[:, :, 2] = ss * c[None, :]
    B[:, :, 3] = ss * s[None, :]
    B = B / sig[None, :, None]
    Bp = B - np.einsum("nm,gmj->gnj", PA, B)
    S = np.einsum("gni,gnj->gij", Bp, Bp)
    z = np.einsum("gni,n->gi", Bp, wres)
    Sinv = np.linalg.pinv(S)
    dchi2 = np.einsum("gi,gij,gj->g", z, Sinv, z)
    imax = int(np.argmax(dchi2))
    # distinct peaks
    order = np.argsort(dchi2)[::-1]
    peaks = []
    for i in order:
        P = float(periods[i])
        if all(abs(P - p["P"]) / p["P"] > 0.15 for p in peaks):
            peaks.append(dict(P=P, dchi2=float(dchi2[i]), idx=int(i)))
        if len(peaks) >= 12:
            break
    print("null chi2 %.1f dof %d; max dchi2 %.1f at P %.1f" %
          (chi20, len(t) - X0.shape[1], dchi2.max(), periods[imax]), flush=True)
    print("peaks", [(round(p["P"], 1), round(p["dchi2"], 1)) for p in peaks[:8]], flush=True)

    # 1000 permutations of standardised null residuals
    rng = np.random.default_rng(20261225 + int(tic))
    resid = r0 / sig
    R = np.empty((len(t), NFAKE))
    for k in range(NFAKE):
        R[:, k] = rng.permutation(resid)
    fake_max = np.empty(NFAKE)
    fake_best = np.empty(NFAKE)
    for k0 in range(0, NFAKE, 250):
        k1 = min(NFAKE, k0 + 250)
        Rc = R[:, k0:k1]
        zf = np.einsum("gni,nk->gik", Bp, Rc)
        q = np.einsum("gij,gjk->gik", Sinv, zf)
        d = np.einsum("gik,gik->gk", zf, q)
        fake_max[k0:k1] = d.max(axis=0)
        fake_best[k0:k1] = periods[d.argmax(axis=0)]
    pval = float(np.mean(fake_max >= dchi2.max()))
    print("fakes max median/p95/max", round(float(np.median(fake_max)), 1),
          round(float(np.percentile(fake_max, 95)), 1), round(float(fake_max.max()), 1),
          "p", pval, flush=True)

    # circular amplitude at best period and at top alias
    def circ_params(P):
        B1 = design_orb_ecc(t, psi, P, 0.0, 0.0)
        X = np.column_stack([X0, B1])
        q, r, ch = fit_linear(X, w, sig)
        return q[-4:], ch

    # eccentric refinement at top 3 peaks

    def fit_ecc(P0, e0=0.2, M00=0.0):
        def res(theta):
            P, e, M0 = np.exp(theta[0]), theta[1], theta[2]
            X = np.column_stack([X0, design_orb_ecc(t, psi, P, e, M0)])
            q, r, ch = fit_linear(X, w, sig)
            return r / sig
        # small grid for e,M0 at fixed P0
        best = (np.inf, 0.0, 0.0)
        for e in np.linspace(0, 0.9, 10):
            for M0 in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                X = np.column_stack([X0, design_orb_ecc(t, psi, P0, e, M0)])
                q, r, ch = fit_linear(X, w, sig)
                if ch < best[0]:
                    best = (ch, e, M0)
        x0 = [np.log(P0), min(best[1], 0.85), best[2]]
        lo = [np.log(300.0), 0.0, best[2] - np.pi]
        hi = [np.log(20000.0), 0.9, best[2] + np.pi]
        try:
            rr = least_squares(res, x0, bounds=(lo, hi), max_nfev=300, diff_step=1e-5)
            P, e, M0 = np.exp(rr.x[0]), rr.x[1], rr.x[2]
            ch = float(rr.fun @ rr.fun)
            return dict(P=P, e=float(e), M0=float(M0), chi2=ch, dchi2=chi20 - ch, success=bool(rr.success))
        except Exception as ex:
            return dict(P=P0, e=float(best[1]), M0=float(best[2]), chi2=float(best[0]),
                        dchi2=chi20 - best[0], success=False)

    ecc_rows = []
    for pk in peaks[:3]:
        f = fit_ecc(pk["P"])
        ecc_rows.append(dict(P_round=pk["P"], dchi2_circ=pk["dchi2"], **f))
        print(" ecc at P %.1f: e %.3f M0 %.2f dchi2 %.1f" % (pk["P"], f["e"], f["M0"], f["dchi2"]), flush=True)
    qbest, chbest = circ_params(periods[imax])
    amp_best = float(np.hypot(qbest[0], qbest[1]) ** 2 + np.hypot(qbest[2], qbest[3]) ** 2) ** 0.5
    pd.DataFrame(dict(P_d=periods, dchi2_circ=dchi2)).to_csv(CACHE / f"astro_scan_{tic}.csv", index=False)
    pd.DataFrame(dict(fake=np.arange(NFAKE), max_dchi2=fake_max, best_P=fake_best)).to_csv(
        CACHE / f"astro_fakes_{tic}.csv", index=False)
    pd.DataFrame(ecc_rows).to_csv(CACHE / f"astro_ecc_{tic}.csv", index=False)
    return dict(tic=tic, n_transits=len(t), span_d=float(t.max() - t.min()),
                chi2_null=float(chi20), dof_null=len(t) - X0.shape[1],
                dchi2_max=float(dchi2.max()), P_best=float(periods[imax]),
                fake_median_max=float(np.median(fake_max)),
                fake_p95=float(np.percentile(fake_max, 95)),
                fake_max=float(fake_max.max()), p=pval,
                amp_best_mas=amp_best, ecc_best_P=ecc_rows[0]["P"],
                ecc_best_e=ecc_rows[0]["e"], ecc_best_dchi2=ecc_rows[0]["dchi2"])


if __name__ == "__main__":
    rows = []
    for tic in TICS:
        rows.append(do_star(tic))
        pd.DataFrame(rows).to_csv(TEAM / "knh_astro_summary.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
