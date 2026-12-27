"""Gaia DR4 single-star epoch astrometry (along-scan positions) for the nine leads.

Rule: teams/deepseek2/RULE_speeds_nine.md (positions part).
Same four models on the along-scan centroids:
  C  = position offset + parallax                       (3 linear)
  L  = C + proper motion (2)                            (5 linear)
  Q  = L + quadratic proper-motion/acceleration terms   (7 linear)  ("parabola")
  O  = L + 4 Thiele-Innes Keplerian orbit columns, e in {0.35,0.65}, p0 phases, P 300-6000 d ("stretched orbit")
500 shuffles: permute the standardized residuals of the PARABOLA fit among the transits (keeping times, scan angles,
parallax factors and errors), refit Q and the full O search; p = share of shuffles with R_O-R_Q at least observed.
"""
from __future__ import annotations

import csv
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from scipy.optimize import minimize

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "speeds9"
OUT = TEAM / "positions_nine.csv"
NINE = [
    "63562828", "232530517", "258090106", "194386142", "49086824",
    "241124870", "28006159", "354158980", "39718089",
]
GAIA = {
    "63562828": "300608235676352512", "232530517": "1480984133313085824",
    "258090106": "1298281378502055296", "194386142": "379790149667277824",
    "49086824": "2939349074769032064", "241124870": "360074463074725120",
    "28006159": "1894125215132974080", "354158980": "406816763954160768",
    "39718089": "1011157007967734272",
}
P_MIN, P_MAX = 300.0, 6000.0
OVERSAMPLE = 8
P0_N = 48
E_GRID = (0.35, 0.65)
E_MAX = 0.90


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def load_astro(tic):
    path = CACHE / f"{tic}_ASTROMETRY.csv"
    V = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                pf = float(r["parallax_factor_al"])
                bary = float(r["obs_time_bary_corr"])
            except Exception:
                continue
            if not (np.isfinite(pf) and np.isfinite(bary)):
                continue
            t = arr(r["obs_time_tcb"])
            try:
                psi = arr(r["scan_pos_angle"])
                w = arr(r["centroid_pos_al"])
                e = arr(r["centroid_pos_error_al"])
                u = arr(r["used_by_agis_al"])
            except Exception:
                continue
            if not t:
                continue
            k = []
            for i in range(len(t)):
                if i == 0:
                    continue
                try:
                    ui = u[i].lower() in ("true", "1", "t")
                except Exception:
                    ui = False
                if not ui:
                    continue
                if w[i].lower() in ("nan", "null", "", "none") or e[i].lower() in ("nan", "null", "", "none"):
                    continue
                k.append(i)
            if len(k) < 1:
                continue
            try:
                ww = np.array([float(w[i]) for i in k])
                ps = np.radians(float(psi[k[0]]))
                tmid = np.mean([int(t[i]) for i in k]) / 86400e9 - 1802.5 + bary / 86400e9
            except Exception:
                continue
            if not np.isfinite(tmid) or not np.all(np.isfinite(ww)):
                continue
            med = np.median(ww)
            mad = 1.48 * np.median(np.abs(ww - med))
            g = np.abs(ww - med) < 5 * max(0.05, mad)
            if g.sum() < 1:
                g = np.ones(len(ww), bool)
            wval = ww[g].mean()
            eval_ = max(0.05, ww[g].std() / np.sqrt(g.sum()))
            V.append(dict(t=tmid, psi=ps, pf=pf, w=wval, e=eval_, nccd=int(g.sum()),
                          multipeak=("t" in r["multipeak"].lower())))
    V.sort(key=lambda z: z["t"])
    return V


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(30):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E = E - dE
        if np.max(np.abs(dE)) < 1e-11:
            break
    return E


class AstroFit:
    def __init__(self, V):
        self.t = np.array([v["t"] for v in V], float)
        self.psi = np.array([v["psi"] for v in V], float)
        self.pf = np.array([v["pf"] for v in V], float)
        self.w = np.array([v["w"] for v in V], float)
        self.e = np.array([v["e"] for v in V], float)
        self.nccd = np.array([v["nccd"] for v in V], float)
        self.multipeak = np.array([v["multipeak"] for v in V], bool)
        self.n = len(self.t)
        self.tref = float(self.t.min())
        self.span = float(self.t.max() - self.t.min())
        self.tmid = 0.5 * (float(self.t.min()) + float(self.t.max()))
        self.yr = (self.t - self.tmid) / 365.25
        self.s = np.sin(self.psi)
        self.c = np.cos(self.psi)
        self.sig = 1.0 / self.e
        self._build_base()

    def _build_base(self):
        n = self.n
        self.DC = np.column_stack([self.s, self.c, self.pf])
        self.DL = np.column_stack([self.s, self.c, self.pf,
                                   self.yr * self.s, self.yr * self.c])
        self.DQ = np.column_stack([self.s, self.c, self.pf,
                                   self.yr * self.s, self.yr * self.c,
                                   self.yr**2 * self.s, self.yr**2 * self.c])
        for name, D in (("C", self.DC), ("L", self.DL), ("Q", self.DQ)):
            self._fit_linear(name, D)

    def _fit_linear(self, name, D, y=None, sig=None):
        w = y if y is None else y
        if y is None:
            w = self.w
            sig = self.e
        ww = 1.0 / sig
        Dw = D * ww[:, None]
        yw = w * ww
        coef, *_ = np.linalg.lstsq(Dw, yw, rcond=None)
        r = yw - Dw @ coef
        setattr(self, f"coef{name}", coef)
        setattr(self, f"chi2{name}", float(r @ r))
        setattr(self, f"res{name}", w - D @ coef)
        return coef, float(r @ r)

    def refit(self, w):
        """Fit C, L, Q to data w; returns dict of chi2 and residuals."""
        out = {}
        ww = self.sig
        for name, D in (("C", self.DC), ("L", self.DL), ("Q", self.DQ)):
            Dw = D * ww[:, None]
            yw = w * ww
            coef, *_ = np.linalg.lstsq(Dw, yw, rcond=None)
            r = yw - Dw @ coef
            out[name] = float(r @ r)
            out[name + "_coef"] = coef
        return out

    def grid(self, w, chi2_line=None):
        """Best orbit over P,e,p0 grid; returns (best chi2, params, chi2_line, chi2_par)."""
        sig = self.sig
        y = w * sig
        QL, _ = np.linalg.qr(self.DL * sig[:, None])
        ry = y - QL @ (QL.T @ y)
        ry2 = ry @ ry
        if chi2_line is None:
            chi2_line = ry2
        # parabola reduction
        extraQ = np.column_stack([self.yr**2 * self.s, self.yr**2 * self.c]) * sig[:, None]
        # residualize against QL
        eQ = extraQ - QL @ (QL.T @ extraQ)
        qq, rq = np.linalg.qr(eQ)
        rq = rq.diagonal()
        goodq = np.abs(rq) > 1e-8 * np.maximum(1.0, np.linalg.norm(eQ, axis=0))
        # simpler: just use lstsq on weighted DQ
        cQ, *_ = np.linalg.lstsq(self.DQ * sig[:, None], y, rcond=None)
        rpar = y - (self.DQ * sig[:, None]) @ cQ
        chi2_par = float(rpar @ rpar)

        fmin, fmax = 1.0 / P_MAX, 1.0 / P_MIN
        df = 1.0 / (OVERSAMPLE * self.span)
        nf = int(np.ceil((fmax - fmin) / df)) + 1
        fs = np.linspace(fmin, fmax, nf)
        Ps = 1.0 / fs
        tt = self.t - self.tref
        p0s = np.arange(P0_N) / P0_N
        best = None
        for e in E_GRID:
            for p0 in p0s:
                M = 2 * np.pi * (tt[None, :] / Ps[:, None] - p0)
                E = kepler_E(M, e)
                X = np.cos(E) - e
                Z = np.sqrt(1 - e * e) * np.sin(E)
                # 4 orbit columns weighted, shape (nf,n,4)
                C = np.empty((nf, self.n, 4))
                C[:, :, 0] = X * self.c[None, :] * sig[None, :]
                C[:, :, 1] = X * self.s[None, :] * sig[None, :]
                C[:, :, 2] = Z * self.c[None, :] * sig[None, :]
                C[:, :, 3] = Z * self.s[None, :] * sig[None, :]
                # residualize against QL
                proj = np.einsum("fni,nk->fik", C, QL)
                C -= np.einsum("fik,nk->fni", proj, QL)
                # Gram-Schmidt the 4 columns per frequency
                norms = np.linalg.norm(C, axis=1)  # (nf,4)
                q = np.zeros_like(C)
                red = np.zeros(nf)
                for j in range(4):
                    v = C[:, :, j].copy()
                    for k in range(j):
                        v -= np.sum(v * q[:, :, k], axis=1)[:, None] * q[:, :, k]
                    nv = np.linalg.norm(v, axis=1)
                    ok = nv > 1e-9
                    q[:, :, j][ok] = v[ok] / nv[ok, None]
                    pj = q[:, :, j] @ ry
                    red += pj * pj
                chi2 = ry2 - red
                i = int(np.argmin(chi2))
                rec = (float(chi2[i]), float(Ps[i]), float(e), float(p0))
                if best is None or rec[0] < best[0]:
                    best = rec
        return best, chi2_line, chi2_par

    def orbit_chi2(self, w, P, e, p0):
        sig = self.sig
        M = 2 * np.pi * ((self.t - self.tref) / P - p0)
        E = kepler_E(M, e)
        X = np.cos(E) - e
        Z = np.sqrt(1 - e * e) * np.sin(E)
        Do = np.column_stack([self.s, self.c, self.pf, self.yr * self.s, self.yr * self.c,
                              X * self.c, X * self.s, Z * self.c, Z * self.s])
        Dw = Do * sig[:, None]
        y = w * sig
        coef, *_ = np.linalg.lstsq(Dw, y, rcond=None)
        r = y - Dw @ coef
        return float(r @ r), coef

    def refine(self, w, start):
        def fun(x):
            P = np.exp(x[0])
            e = x[1]
            if P < P_MIN or P > P_MAX or e < 0 or e > E_MAX:
                return 1e30
            c, _ = self.orbit_chi2(w, P, e, x[2])
            return c
        x0 = np.array([np.log(start[1]), np.clip(start[2], 0, E_MAX), start[3]])
        bounds = [(np.log(P_MIN), np.log(P_MAX)), (0.0, E_MAX), (-0.5, 1.5)]
        res = minimize(fun, x0, method="Nelder-Mead", bounds=bounds,
                       options={"maxiter": 600, "xatol": 1e-6, "fatol": 1e-7})
        x = res.x
        res2 = minimize(fun, x, method="Powell", bounds=bounds,
                        options={"maxiter": 400, "xtol": 1e-6, "ftol": 1e-7})
        if res2.fun < res.fun:
            x = res2.x
        P = float(np.exp(x[0]))
        e = float(np.clip(x[1], 0, E_MAX))
        p0 = float(x[2] % 1.0)
        chi2, coef = self.orbit_chi2(w, P, e, p0)
        if chi2 > start[0]:
            P, e, p0 = float(start[1]), float(start[2]), float(start[3])
            chi2, coef = self.orbit_chi2(w, P, e, p0)
        return dict(chi2=chi2, P=P, e=e, p0=p0, coef=coef)


def ti_to_elements(A, B, F, G):
    p = (A * A + B * B + F * F + G * G) / 2
    q = A * G - B * F
    a = np.sqrt(p + np.sqrt(max(0.0, (p - q) * (p + q))))
    ci = q / (a * a) if a > 0 else np.nan
    wpO = np.arctan2(B - F, A + G)
    wmO = np.arctan2(-B - F, A - G)
    w = np.degrees((wpO + wmO) / 2) % 180
    Om = np.degrees((wpO - wmO) / 2) % 180
    return float(a), float(np.degrees(np.arccos(np.clip(ci, -1, 1)))), float(w), float(Om)


def fit_positions(AF, n_shuffle=500, seed=20261225, verbose=True):
    w = AF.w
    n = AF.n
    chi2C = AF.chi2C
    chi2L = AF.chi2L
    chi2Q = AF.chi2Q
    best, _, _ = AF.grid(w)
    orbit = AF.refine(w, best)
    chi2O = orbit["chi2"]
    if verbose:
        print(f"  C={chi2C:.1f} L={chi2L:.1f} Q={chi2Q:.1f} O={chi2O:.1f} grid={best[0]:.1f} "
              f"dchi2={chi2Q - chi2O:.1f} P={orbit['P']:.1f} e={orbit['e']:.3f} p0={orbit['p0']:.3f}", flush=True)

    # residuals of parabola in data units, standardized
    coefQ = AF.refit(w)["Q_coef"]
    mQ = AF.DQ @ coefQ
    rQ = w - mQ
    zQ = rQ / AF.e
    # line residuals for optional second null
    coefL = AF.refit(w)["L_coef"]
    mL = AF.DL @ coefL
    rL = w - mL
    zL = rL / AF.e

    rng = np.random.default_rng(seed)
    dchi2_s = np.empty(n_shuffle)
    dchi2_line_s = np.empty(n_shuffle)  # Q->O improvement under line-residual null
    for k in range(n_shuffle):
        perm = rng.permutation(n)
        # null 1: parabola is true: permute standardized parabola residuals
        wp = mQ + zQ[perm] * AF.e
        b, _, qp = AF.grid(wp)
        op = AF.refine(wp, b)
        dchi2_s[k] = qp - op["chi2"]
        # null 2: line is true
        wp2 = mL + zL[perm] * AF.e
        b2, _, qp2 = AF.grid(wp2)
        op2 = AF.refine(wp2, b2)
        dchi2_line_s[k] = qp2 - op2["chi2"]
        if verbose and (k + 1) % 50 == 0:
            print(f"    shuffle {k+1}/{n_shuffle} elapsed {time.time()-T0:.0f}s", flush=True)

    dchi2_obs = chi2Q - chi2O
    p_par = (1 + int((dchi2_s >= dchi2_obs - 1e-9).sum())) / (1 + n_shuffle)
    # also a raw-permutation analogue: shuffle standardized residuals of the line fit and compare R_O - R_Q
    p_line = (1 + int((dchi2_line_s >= dchi2_obs - 1e-9).sum())) / (1 + n_shuffle)
    out = dict(
        tic=None, gaia=None, n_transits=int(n),
        t_first=float(AF.t.min()), t_last=float(AF.t.max()), span_d=float(AF.span),
        tref_btjd=float(AF.tref - 1802.5),
        med_err_mas=float(np.median(AF.e)), w_rms_mas=float(np.std(w)),
        n_multipeak=int(AF.multipeak.sum()), median_nccd=float(np.median(AF.nccd)),
        chi2_const=float(chi2C), chi2_line=float(chi2L), chi2_par=float(chi2Q),
        chi2_orbit=float(chi2O),
        dchi2_par=float(dchi2_obs),
        dbic_par=float(dchi2_obs - 2 * np.log(n)),
        dchi2_line=float(chi2L - chi2O),
        chi2_red_const=float(chi2C / max(n - 3, 1)),
        chi2_red_line=float(chi2L / max(n - 5, 1)),
        chi2_red_par=float(chi2Q / max(n - 7, 1)),
        chi2_red_orbit=float(chi2O / max(n - 9, 1)),
        P=orbit["P"], e=orbit["e"], p0=orbit["p0"],
        P_grid=float(best[1]), e_grid=float(best[2]), p0_grid=float(best[3]),
        p_shuffle_par=float(p_par), p_shuffle_line=float(p_line),
        n_shuf=int(n_shuffle), n_shuf_ge=int((dchi2_s >= dchi2_obs - 1e-9).sum()),
        shuf_dchi2_med=float(np.median(dchi2_s)) if n_shuffle else np.nan,
        shuf_dchi2_p95=float(np.percentile(dchi2_s, 95)) if n_shuffle else np.nan,
        shuf_dchi2_max=float(np.max(dchi2_s)) if n_shuffle else np.nan,
        date_peri_btjd=float(AF.tref - 1802.5 + orbit["p0"] * orbit["P"]),
    )
    coef = orbit["coef"]
    out["gamma_pos_sin"] = float(coef[0])
    out["gamma_pos_cos"] = float(coef[1])
    out["plx_mas"] = float(coef[2])
    out["pm_sin"] = float(coef[3])
    out["pm_cos"] = float(coef[4])
    A, B, F, G = coef[5], coef[6], coef[7], coef[8]
    out["A_mas"] = float(A); out["B_mas"] = float(B); out["F_mas"] = float(F); out["G_mas"] = float(G)
    try:
        a, inc, om, Om = ti_to_elements(A, B, F, G)
        out.update(a_phot_mas=a, inc_deg=inc, omega_deg=om, Omega_deg=Om)
    except Exception:
        out.update(a_phot_mas=np.nan, inc_deg=np.nan, omega_deg=np.nan, Omega_deg=np.nan)
    # fitted 2D displacement over the observed times (in mas)
    M = 2 * np.pi * ((AF.t - AF.tref) / orbit["P"] - orbit["p0"])
    E = kepler_E(M, orbit["e"])
    X = np.cos(E) - orbit["e"]
    Z = np.sqrt(1 - orbit["e"] ** 2) * np.sin(E)
    dx = A * X + F * Z
    dy = B * X + G * Z
    rr = np.hypot(dx, dy)
    out["peak_to_peak_2d_mas"] = float(rr.max() - rr.min())
    out["max_offset_mas"] = float(rr.max())
    # along-scan fitted signal amplitude
    along = dx * AF.s + dy * AF.c
    out["amp_al_mas"] = float(0.5 * (along.max() - along.min()))
    return out, orbit, best


T0 = time.time()


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else NINE
    rows = []
    for tic in only:
        print(f"=== {tic} ===", flush=True)
        V = load_astro(tic)
        AF = AstroFit(V)
        st = time.time()
        print(f"  transits {len(V)} multipeak {int(AF.multipeak.sum())} med_err {np.median(AF.e):.3f} "
              f"w_rms {np.std(AF.w):.2f} chi2C {AF.chi2C:.1f} chi2L {AF.chi2L:.1f} chi2Q {AF.chi2Q:.1f}", flush=True)
        out, orbit, best = fit_positions(AF, n_shuffle=500, seed=20261225 + int(tic), verbose=True)
        out["tic"] = tic
        out["gaia"] = GAIA[tic]
        out["elapsed_s"] = round(time.time() - st, 1)
        rows.append(out)
        pd.DataFrame(rows).to_csv(OUT, index=False)
        print("  saved", OUT.name, "rows", len(rows), "elapsed", round(time.time() - st, 1), flush=True)


if __name__ == "__main__":
    main()
