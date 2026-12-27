"""Own double-lined Gaia RVS orbit fit for the stretch e sin(omega).

For each trial stretch es=e sin(omega), the eclipse gap phase f fixes
e cos(omega) (see planet_turning.solve_c).  The RV shape of star 1 is then
fixed up to gamma, K1, K2.  At each visit the two measured RVs are assigned to
the two stars in whichever order fits better; assignment and K are solved
iteratively.  The stretch with the smallest scatter is adopted.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import planet_timing as pt
from planet_turning import gap_phase, solve_c, PRIMARY, dfdw

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"
GAIA = OUT / "gaia"


def kep(M, e):
    M = (M + np.pi) % (2 * np.pi) - np.pi
    E = M + e * np.sin(M)
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def shape_curve(t, P, T0, e, w):
    """RV shape of the star that is hidden at T0 (up to an overall sign)."""
    nu0 = np.pi / 2 - w
    E0 = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu0 / 2), np.sqrt(1 + e) * np.cos(nu0 / 2))
    M0 = E0 - e * np.sin(E0)
    E = kep(M0 + 2 * np.pi * (t - T0) / P, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return np.cos(w + nu) + e * np.cos(w)


def fit_double(t, a, b, ea, eb, sh):
    """Fit gamma,K1,K2 with per-visit line assignment. Return scatter and params."""
    n = len(t)
    best = None
    w0 = np.sqrt(1.0 / (ea ** 2 + 1e-6))
    w1 = np.sqrt(1.0 / (eb ** 2 + 1e-6))
    for sgn in (1, -1):
        for K1_0, K2_0 in ((60, 60), (30, 60), (60, 30), (100, 100), (20, 20)):
            gamma = float(np.median(0.5 * (a + b)))
            K1, K2 = sgn * K1_0, sgn * K2_0
            m = np.ones(n, bool)
            sw = np.ones(n, bool)
            for it in range(15):
                p1 = gamma + K1 * sh
                p2 = gamma - K2 * sh
                r_direct = ((a - p1) ** 2 + (b - p2) ** 2)
                r_swap = ((b - p1) ** 2 + (a - p2) ** 2)
                sw = r_swap < r_direct
                v1 = np.where(sw, b, a)
                v2 = np.where(sw, a, b)
                e1 = np.where(sw, eb, ea)
                e2 = np.where(sw, ea, eb)
                X = np.r_[np.c_[np.ones(n), sh, 0 * sh], np.c_[np.ones(n), 0 * sh, -sh]]
                y = np.r_[v1, v2]
                er = np.r_[e1, e2]
                ww = 1.0 / np.hypot(er, 2.0)
                # robust weights
                ww = ww * np.sqrt(1.0 / np.maximum(1.0, abs(y - X @ np.array([gamma, K1, K2])) * ww / 3.0))
                Xw = X * ww[:, None]
                q, *_ = np.linalg.lstsq(Xw, y * ww, rcond=None)
                gamma, K1, K2 = q
            r = y - X @ q
            robust = float(np.median(np.abs(r)) * 1.4826)
            if best is None or robust < best[0]:
                best = (robust, gamma, K1, K2, int(sw.sum()))
    return best


def rv_double_stretch(tic, es_grid):
    f = float(np.loadtxt(OUT / "planet_f_for_turning.txt")) if False else None
    return None


def main():
    # gap f from the clean measured phases (primary = deeper)
    es_grid = np.round(np.arange(-0.8, 0.8001, 0.01), 3)
    gaps = pd.read_csv(OUT / "planet_gaps.csv")
    res = []
    for tic in pt.STARS:
        fp = GAIA / f"{tic}_RVS_DOUBLE.csv"
        if not fp.exists():
            print(tic, "no RVS_DOUBLE file", flush=True)
            continue
        d = pd.read_csv(fp)
        print("====", tic, d.shape, flush=True)
        cols = d.columns.tolist()
        if not {"radial_velocity_primary", "radial_velocity_secondary"}.issubset(cols):
            print("no primary/secondary cols", cols[:10])
            continue
        ok = (d.rv_validity_flag_primary.astype(str).str.lower() == "true") & \
             (d.rv_validity_flag_secondary.astype(str).str.lower() == "true")
        q = d[ok].copy()
        print("valid double rows", len(q), flush=True)
        if len(q) < 6:
            continue
        t = q.obs_time_rv.to_numpy(float)
        a = q.radial_velocity_primary.to_numpy(float)
        b = q.radial_velocity_secondary.to_numpy(float)
        ea = q.radial_velocity_primary_error.to_numpy(float)
        eb = q.radial_velocity_secondary_error.to_numpy(float)
        m = (np.isfinite(t) & np.isfinite(a) & np.isfinite(b) & np.isfinite(ea) & np.isfinite(eb)
             & (np.abs(a) < 400) & (np.abs(b) < 400))
        t, a, b, ea, eb = t[m], a[m], b[m], ea[m], eb[m]
        print("after |v|<400 filter", len(t), flush=True)

        g = gaps[(gaps.tic == tic) & (gaps.kind == "clean")]
        dg = g.dg.to_numpy(float)
        f = float(np.mod(np.mean(dg) if PRIMARY[tic] == "p" else -np.mean(dg), 1.0))
        # photometric period from our times
        tt = pd.read_csv(OUT / "planet_times_all.csv")
        gt = tt[(tt.tic == tic) & (tt.kind == "clean")]
        if len(gt) < 4:
            gt = tt[(tt.tic == tic) & (tt.kind == "best")]
        X = np.c_[np.ones(len(gt)), (gt.type == "s").astype(float), gt.cycle.to_numpy(float)]
        qq, *_ = np.linalg.lstsq(X, gt.time_btjd.to_numpy(float), rcond=None)
        P = float(qq[2])
        # rough main-eclipse epoch from our clean primary times
        gp = gt[gt.type == ("p" if PRIMARY[tic] == "p" else "s")]
        T0 = float(gp.time_btjd.mean())
        print("P", P, "T0", T0, "f", f, "n", len(t), flush=True)

        best = None
        scan = []
        for es in es_grid:
            c, e, w = solve_c(f, es)
            if not np.isfinite(c):
                continue
            sh = shape_curve(t, P, T0, e, w)
            r = fit_double(t, a, b, ea, eb, sh)
            if r is None:
                continue
            scan.append((es, r[0], r[1], r[2], r[3], e, c))
            if best is None or r[0] < best[1]:
                best = (es, r[0], r[1], r[2], r[3], e, c)
        if best is None:
            continue
        scan = pd.DataFrame(scan, columns=["es", "scatter", "gamma", "K1", "K2", "e", "ecosw"])
        scan.to_csv(OUT / f"{tic}_rvdouble_scan.csv", index=False)
        print("best es", best[0], "scatter", round(best[1], 3),
              "K", round(best[2], 1), round(best[3], 1), "e", round(best[5], 3), flush=True)
        res.append(dict(tic=tic, n=len(t), P=P, f=f, es=best[0], scatter=best[1],
                        gamma=best[2], K1=best[3], K2=best[4], e=best[5], ecosw=best[6]))
    if res:
        out = pd.DataFrame(res)
        out.to_csv(OUT / "planet_rvdouble_fit.csv", index=False)
        print(out.to_string())


if __name__ == "__main__":
    main()
