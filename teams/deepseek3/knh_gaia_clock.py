"""Gaia single-brightness eclipse clock (own implementation) for next-hidden targets.

For each star: Fourier template from the Gaia G brightness points folded at
P_in (K by BIC 4..13); linearised timing residuals dt = -(y-T)/T' * P;
fit a stretched Keplerian to dt with a straight-line baseline (absorbs
period error and an arbitrary phase) over P_out 300-20000 d.  Saves
knh_gaia_clock_summary.csv and per-star fit/residual tables.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden" / "gaia"
TGT = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
P_IN = dict(zip(TGT.ID, TGT.P_in.astype(float)))

PGRID = np.geomspace(300.0, 20000.0, 110)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(25):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-11:
            break
    return E


def design_base(t):
    return np.column_stack([np.ones(len(t)), (t - t.mean()) / 1000.0])


def orbit_cols(t, P, e, phi, tmean):
    M = 2 * np.pi * (t - tmean) / P + phi
    E = kepler_E(M, e)
    return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)


def wls(D, y, s):
    w = 1.0 / s
    co, *_ = np.linalg.lstsq(D * w[:, None], y * w, rcond=None)
    r = (y - D @ co) / s
    return float(r @ r), co, r


def main():
    rows = []
    for tic in TICS:
        d = pd.read_csv(CACHE / f"{tic}_PHOTOMETRY.csv")
        t = d.g_obs_time.to_numpy(float) - 1802.5
        f = d.g_flux.to_numpy(float)
        e = d.g_flux_error.to_numpy(float)
        m = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
        t, f, e = t[m], f[m], e[m]
        med = np.median(f)
        y = f / med - 1.0
        s = e / med
        P = P_IN[tic]
        print("\n===", tic, "Ngaia", len(t), "P_in", P, flush=True)
        # template, K by BIC 4..13
        phi = t / P
        best = None
        for K in range(4, 14):
            cols = [np.ones(len(t))]
            for k in range(1, K + 1):
                cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
            X = np.column_stack(cols)
            c2, co, r = wls(X, y, s)
            bic = c2 + X.shape[1] * np.log(len(t))
            if best is None or bic < best[0]:
                best = (bic, K, co, c2, X)
        bic, K, co, c2, X = best
        T = X @ co
        dT = np.zeros(len(t))
        for k in range(1, K + 1):
            a, b = co[2 * k - 1], co[2 * k]
            dT += 2 * np.pi * k * (-a * np.sin(2 * np.pi * k * phi) + b * np.cos(2 * np.pi * k * phi))
        slope_pct = np.percentile(np.abs(dT), 90)
        sel = np.abs(dT) > 0.15 * slope_pct
        sc = 1.4826 * np.median(np.abs((y - T)[sel] - np.median((y - T)[sel])))
        # empirical scatter (not formal flux error) because Gaia errors underestimate the scatter
        sc_use = max(sc, np.median(s))
        # timing residuals: delay positive = eclipse late
        dt = -(y - T) / dT * P * 86400.0
        dterr = (sc_use / np.abs(dT)) * P * 86400.0
        tt = t[sel]; dd = dt[sel]; ss = dterr[sel]
        print("K", K, "template rms", round(float(np.std(y - T)), 5),
              "emp sc", round(float(sc), 5), "used", int(sel.sum()), "of", len(t),
              "dt rms", round(float(np.std(dd)), 1), "med err", round(float(np.median(ss)), 1), flush=True)
        tmean = tt.mean()
        B = design_base(tt)
        c_lin, co_lin, _ = wls(B, dd, ss)
        ssr = float(np.sum((dd / ss) ** 2))
        # grid
        sw = 1.0 / ss
        Q, _ = np.linalg.qr(B * sw[:, None])
        yw = dd * sw
        yp = yw - Q @ (Q.T @ yw)
        sser = float(yp @ yp)
        out = np.empty((len(PGRID), len(EGRID), len(PHIGRID)))
        for ip, Pg in enumerate(PGRID):
            t0 = 2 * np.pi * (tt - tmean) / Pg
            for ie, ee in enumerate(EGRID):
                M = t0[None, None, :] + PHIGRID[:, None, None]
                E = kepler_E(M, ee)
                Bc = np.stack([np.cos(E) - ee, np.sqrt(1 - ee * ee) * np.sin(E)], axis=-1)  # (nphi,1,N,2)
                Bc = Bc * sw[None, None, :, None]
                Bc = Bc - np.einsum("ni,...ij->...nj", Q, np.einsum("ni,...nj->...ij", Q, Bc))
                h11 = np.einsum("...i,...i->...", Bc[..., 0], Bc[..., 0])
                h22 = np.einsum("...i,...i->...", Bc[..., 1], Bc[..., 1])
                h12 = np.einsum("...i,...i->...", Bc[..., 0], Bc[..., 1])
                v1 = np.einsum("...i,i->...", Bc[..., 0], yp)
                v2 = np.einsum("...i,i->...", Bc[..., 1], yp)
                det = h11 * h22 - h12 * h12
                with np.errstate(divide="ignore", invalid="ignore"):
                    cg = sser - (h22 * v1 * v1 - 2 * h12 * v1 * v2 + h11 * v2 * v2) / det
                cg[~np.isfinite(cg)] = sser
                out[ip, ie] = cg[:, 0]
        imin = np.unravel_index(np.argmin(out), out.shape)
        P0, e0, ph0 = PGRID[imin[0]], EGRID[imin[1]], PHIGRID[imin[2]]
        print("grid best chi2 %.1f (line %.1f) P %.1f e %.2f dchi2 %.1f" %
              (out[imin], c_lin, P0, e0, c_lin - out[imin]), flush=True)
        # refine
        def resid(x):
            Pg, ee, ph = np.exp(x[0]), x[1], x[2]
            b1, b2 = orbit_cols(tt, Pg, ee, ph, tmean)
            D = np.column_stack([B, b1, b2])
            return wls(D, dd, ss)[2]
        try:
            sol = least_squares(resid, [np.log(P0), min(e0, 0.84), ph0],
                                bounds=([np.log(300.0), 0.0, ph0 - np.pi],
                                        [np.log(20000.0), 0.85, ph0 + np.pi]),
                                max_nfev=400, xtol=1e-11, ftol=1e-11)
            Pfit, efit, phifit = np.exp(sol.x[0]), sol.x[1], sol.x[2]
            b1, b2 = orbit_cols(tt, Pfit, efit, phifit, tmean)
            chi2, cof, _ = wls(np.column_stack([B, b1, b2]), dd, ss)
        except Exception as ex:
            print("refine failed", repr(ex)[:100], flush=True)
            Pfit, efit, phifit, chi2 = P0, e0, ph0, float(out[imin])
        dchi = c_lin - chi2
        dbic = dchi - 5 * np.log(len(tt))
        # aliases from grid: best different period >20%
        mask = np.abs(np.log(PGRID / Pfit)) > 0.2
        alt_chi, alt_P, alt_e = np.nan, np.nan, np.nan
        if mask.any():
            sub = out[mask]
            j = np.unravel_index(np.argmin(sub), sub.shape)
            alt_P = PGRID[np.where(mask)[0][j[0]]]
            alt_e = EGRID[j[1]]
            alt_chi = float(sub[j])
        print("refined P %.2f e %.3f chi2 %.1f dchi2 %.1f dBIC %.1f alt P %.1f dchi2 %.1f" %
              (Pfit, efit, chi2, dchi, dbic, alt_P, (alt_chi - chi2) if np.isfinite(alt_chi) else np.nan), flush=True)
        pd.DataFrame(dict(t=tt, dt=dd, err=ss)).to_csv(CACHE / f"gclk_{tic}_resid.csv", index=False)
        pd.DataFrame(dict(P=PGRID, dchi2=(c_lin - np.min(out, axis=(1, 2))))).to_csv(
            CACHE / f"gclk_{tic}_profile.csv", index=False)
        rows.append(dict(tic=tic, n_gaia=len(t), n_used=int(sel.sum()), K=K,
                         template_rms=float(np.std(y - T)), emp_scatter=float(sc),
                         chi2_line=c_lin, dof_line=len(tt) - 2, chi2_orbit=chi2,
                         dchi2=dchi, dBIC=dbic, P=Pfit, e=efit, phi=phifit,
                         t_peri=float(tmean - phifit * Pfit / (2 * np.pi)),
                         alt_P=float(alt_P), alt_e=float(alt_e),
                         alt_dchi2=float(alt_chi - chi2) if np.isfinite(alt_chi) else np.nan))
        pd.DataFrame(rows).to_csv(TEAM / "knh_gaia_clock_summary.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
