"""Own fit of Gaia DR4 epoch astrometry for TIC 158631654 (6-heavy-dark).

The EPOCH_ASTROMETRY CSV has one row per transit with tuples of 10 CCD values.
We build the along-scan centroid position per transit (same data-reduction
choice as in the board discussion: used_by_agis_al, drop CCD 0, robust average)
and fit a four-parameter Keplerian orbit (P, e, tp; Thiele-Innes linear
coefficients) plus position, proper motion and parallax.
"""
from __future__ import annotations

import csv
import pathlib

import numpy as np
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "gaia"
TWO_PI = 2 * np.pi


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def load(path=None, drop_first=True):
    path = path or GAIA / "EPOCH_ASTROMETRY.csv"
    w0 = []
    V = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if not r["parallax_factor_al"].strip():
                w0.append(len(V))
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
                w0.append(len(V))
                continue
            ww = np.array([float(w[i]) for i in k])
            ee = np.array([float(e[i]) for i in k])
            m = np.median(ww)
            mad = 1.48 * np.median(np.abs(ww - m))
            g = np.abs(ww - m) < 5 * max(0.05, mad)
            tmid = np.mean([int(t[i]) for i in k]) / 86400e9 - 1802.5 + float(
                r["obs_time_bary_corr"]
            ) / 86400e9
            V.append(
                dict(
                    t=tmid,
                    psi=np.radians(float(psi[k[0]])),
                    pf=pf,
                    w=ww[g].mean(),
                    e=max(0.05, ww[g].std() / np.sqrt(g.sum())),
                    e_raw=np.sqrt(1 / np.sum(1 / ee[g] ** 2)),
                    nccd=int(g.sum()),
                    multipeak="t" in r["multipeak"].lower(),
                )
            )
    V.sort(key=lambda z: z["t"])
    return V, w0


def E_of_time(t, P, tp, e):
    """Eccentric anomaly by Newton iteration."""
    M = (TWO_PI * (t - tp) / P) % TWO_PI
    E = M.copy()
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def design(t, psi, pf, orb=None, poly=1, tmid=1600.0, scale=365.25):
    """Design matrix for along-scan w(t) in mas.

    Columns: sin(psi), cos(psi), parallax factor, proper-motion terms
    (yr*sin, yr*cos), then [x cos psi, x sin psi, z cos psi, z sin psi].
    """
    y = (t - tmid) / scale
    s, c = np.sin(psi), np.cos(psi)
    cols = [s, c, pf]
    for k in range(1, poly + 1):
        cols += [y**k * s, y**k * c]
    if orb is not None:
        P, e, tp = orb
        E = E_of_time(t, P, tp, e)
        x = np.cos(E) - e
        z = np.sqrt(1 - e * e) * np.sin(E)
        cols += [x * c, x * s, z * c, z * s]
    return np.array(cols).T


def fit_linear(X, y, sig):
    A = X / sig[:, None]
    q, *_ = np.linalg.lstsq(A, y / sig, rcond=None)
    r = y - X @ q
    chi2 = np.sum((r / sig) ** 2)
    return q, r, chi2


def ti_to_elements(A, B, F, G):
    p = (A * A + B * B + F * F + G * G) / 2
    q = A * G - B * F
    a = np.sqrt(p + np.sqrt(max(0.0, (p - q) * (p + q))))
    ci = q / a**2
    wpO = np.arctan2(B - F, A + G)
    wmO = np.arctan2(-B - F, A - G)
    w = np.degrees((wpO + wmO) / 2) % 180
    O = np.degrees((wpO - wmO) / 2) % 180
    return a, np.degrees(np.arccos(np.clip(ci, -1, 1))), w, O


def linear_solution(V, P, e, tp, poly=1):
    t = np.array([v["t"] for v in V])
    psi = np.array([v["psi"] for v in V])
    pf = np.array([v["pf"] for v in V])
    w = np.array([v["w"] for v in V])
    sig = np.array([v["e"] for v in V])
    X = design(t, psi, pf, orb=(P, e, tp), poly=poly)
    q, r, chi2 = fit_linear(X, w, sig)
    return q, r, chi2, X, w, sig


def nonlinear_profile(V, P, e, tp, poly=1):
    """Return chi2 for fixed nonlinear orbital params."""
    return linear_solution(V, P, e, tp, poly=poly)[2]


def refine(V, P0, e0, tp0, poly=1, bounds=None):
    """Nonlinear refine P, e, tp using least_squares on linear-profiled chi2."""
    if bounds is None:
        bounds = ([P0 * 0.7, 0.0, tp0 - 3 * P0], [P0 * 1.3, 0.9, tp0 + 3 * P0])

    def residual(x):
        q, r, chi2, *_ = linear_solution(V, x[0], x[1], x[2], poly=poly)
        return r

    res = least_squares(
        residual,
        x0=[P0, e0, tp0],
        bounds=bounds,
        x_scale=[1.0, 0.01, 10.0],
        max_nfev=200,
        diff_step=1e-4,
    )
    return res


if __name__ == "__main__":
    V, w0 = load()
    print("transits kept", len(V), "skipped", len(w0))
    t = np.array([v["t"] for v in V])
    w = np.array([v["w"] for v in V])
    e = np.array([v["e"] for v in V])
    print("time range", t.min(), t.max(), "median err", np.median(e), "rms w", w.std())
    print("multipeak transits", sum(v["multipeak"] for v in V))
    # NSS orbit converted: t_periastron days since J2010.0 -> BTJD
    Pn = 420.7989607671729
    en = 0.15349181084416819
    tpn = 62.932911192718166 - 1802.5
    for poly in (1, 2, 3):
        q, r, chi2, X, ww, sig = linear_solution(V, Pn, en, tpn, poly=poly)
        a, inc, om, O = ti_to_elements(*q[-4:])
        print(
            f"NSS orbit poly={poly}: chi2={chi2:.1f} n={len(V)} rms={r.std():.3f} mas "
            f"a={a:.3f} mas i={inc:.2f} deg omega={om:.2f} Omega={O:.2f} "
            f"plx={q[2]:.4f} pm={q[3]:.3f},{q[4]:.3f}"
        )
    # scan P around, with e,tp fixed to NSS
    Ps = np.linspace(380, 460, 81)
    chis = [nonlinear_profile(V, p, en, tpn) for p in Ps]
    print("best P at fixed e,tp:", Ps[np.argmin(chis)], "chi2", min(chis))
    # circular scan over broad range (e=0, tp=0) to look for aliases
    Ps2 = np.exp(np.linspace(np.log(5), np.log(3000), 500))
    chi2_0, *_ = linear_solution(V, Pn, en, tpn)[0], 0, 0, 0, 0, 0
    # linear model chi2 (no orbit)
    t = np.array([v["t"] for v in V])
    psi = np.array([v["psi"] for v in V])
    pf = np.array([v["pf"] for v in V])
    sig = np.array([v["e"] for v in V])
    X0 = design(t, psi, pf, orb=None, poly=1)
    q0, r0, chi20 = fit_linear(X0, w, sig)
    print("no-orbit chi2", chi20)
    best = []
    for p in Ps2:
        ch = nonlinear_profile(V, p, 0.0, 0.0, poly=1)
        best.append(ch)
    best = np.array(best)
    order = np.argsort(best)[:15]
    print("circular scan best periods:")
    for i in order:
        print(f"  P={Ps2[i]:.2f} chi2={best[i]:.1f}")
