"""Permutation null for the Gaia-speed orbit detections (next-hidden).

Null: inner binary harmonics + parabola + residuals permuted among visit
times.  Every fake gets the same full P/e/phase grid, same linear
amplitudes (sign free) as the real fit.  Reports p for delta-chi2(orbit vs
parabola) and compares the real grid maximum.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
GAIA = CACHE / "gaia"
TGT = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
P_IN = dict(zip(TGT.ID, TGT.P_in.astype(float)))
SP = pd.read_csv(TEAM / "knh_speeds.csv", dtype={"tic": str}).set_index("tic")
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
PGRID = 1.0 / np.linspace(1.0 / 20000.0, 1.0 / 300.0, 70)
EGRID = np.linspace(0.0, 0.85, 9)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)
F = 500


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(22):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-11:
            break
    return E


def design(t, Pin, K, poly):
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / Pin
        cols += [np.cos(a), np.sin(a)]
    tau = (t - t.mean()) / (t.max() - t.min())
    for p in range(1, poly + 1):
        cols.append(tau ** p)
    return np.column_stack(cols)


def main():
    rows = []
    for tic in TICS:
        d = pd.read_csv(GAIA / f"{tic}_RVS_SINGLE.csv")
        valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
        rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
        er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
        m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
        q = d[m]
        t = q["obs_time_rv"].to_numpy(float) - 1802.5
        v = rv[m].to_numpy(float)
        s = np.maximum(er[m].to_numpy(float), 0.1)
        o = np.argsort(t); t, v, s = t[o], v[o], s[o]
        n = len(t)
        K = int(SP.loc[tic, "K_inner"]); Pin = P_IN[tic]
        w = 1.0 / s
        N0 = design(t, Pin, K, 0)
        N2 = design(t, Pin, K, 2)
        cop = np.linalg.lstsq(N2 * w[:, None], v * w, rcond=None)[0]
        r2 = (v - N2 @ cop) * w
        c2par = float(r2 @ r2)
        # null centered residuals around parabola
        mod = N2 @ cop
        ry = (v - mod) * w
        Q0, _ = np.linalg.qr(N0 * w[:, None])
        yw = v * w
        yperp = yw - Q0 @ (Q0.T @ yw)
        sser = float(yperp @ yperp)
        # real grid
        best_real = np.inf
        bestP_real = np.nan
        for ip, P in enumerate(PGRID):
            t0 = 2 * np.pi * t / P
            for ie, e in enumerate(EGRID):
                M = PHIGRID[:, None] + t0[None, :]
                E = kepler_E(M, e)
                den = 1 - e * np.cos(E)
                C = (np.cos(E) / den) * w[None, :]
                S = (np.sin(E) / den) * w[None, :]
                C = C - (C @ Q0) @ Q0.T
                S = S - (S @ Q0) @ Q0.T
                cc = np.einsum("ij,ij->i", C, C); ss = np.einsum("ij,ij->i", S, S)
                cs = np.einsum("ij,ij->i", C, S)
                det = cc * ss - cs * cs
                vc = C @ yperp; vs = S @ yperp
                with np.errstate(divide="ignore", invalid="ignore"):
                    chi = sser - (ss * vc * vc - 2 * cs * vc * vs + cc * vs * vs) / det
                chi[~np.isfinite(chi)] = sser
                j = int(np.argmin(chi))
                if chi[j] < best_real:
                    best_real = float(chi[j]); bestP_real = P
        real_dchi = c2par - best_real
        # fakes
        rng = np.random.default_rng(20261225 + int(tic))
        R = np.array([rng.permutation(ry) for _ in range(F)])  # standardised residuals (N,? -> F,N)
        Yf = mod[None, :] + R * s[None, :]  # (F,N)
        Yfw = Yf * w[None, :]
        YperpF = Yfw - (Yfw @ Q0) @ Q0.T  # (F,N)
        sserF = np.sum(YperpF ** 2, axis=1)
        # parabola chi2 for each fake
        A2 = N2 * w[:, None]
        coefF = np.linalg.lstsq(A2, Yfw.T, rcond=None)[0]
        rparF = Yfw.T - A2 @ coefF
        chi2parF = np.sum(rparF ** 2, axis=0)  # (F,)
        bestF = np.full(F, np.inf)
        for ip, P in enumerate(PGRID):
            t0 = 2 * np.pi * t / P
            for ie, e in enumerate(EGRID):
                M = PHIGRID[:, None] + t0[None, :]
                E = kepler_E(M, e)
                den = 1 - e * np.cos(E)
                C = (np.cos(E) / den) * w[None, :]
                S = (np.sin(E) / den) * w[None, :]
                C = C - (C @ Q0) @ Q0.T
                S = S - (S @ Q0) @ Q0.T
                cc = np.einsum("ij,ij->i", C, C); ss = np.einsum("ij,ij->i", S, S)
                cs = np.einsum("ij,ij->i", C, S)
                det = cc * ss - cs * cs
                vc = C @ YperpF.T  # (nphi,F)
                vs = S @ YperpF.T
                with np.errstate(divide="ignore", invalid="ignore"):
                    c = sserF[None, :] - (ss[:, None] * vc * vc - 2 * cs[:, None] * vc * vs + cc[:, None] * vs * vs) / det[:, None]
                c[~np.isfinite(c)] = np.nan
                mn = np.nanmin(c, axis=0)
                bestF = np.minimum(bestF, mn)
        dchiF = chi2parF - bestF
        p = float(np.mean(dchiF >= real_dchi))
        print(tic, "real grid dchi2", round(real_dchi, 2), "bestP", round(bestP_real, 1),
              "fake med/p95/max", round(float(np.median(dchiF)), 1), round(float(np.percentile(dchiF, 95)), 1),
              round(float(dchiF.max()), 1), "nge", int(np.sum(dchiF >= real_dchi)), "p", p, flush=True)
        rows.append(dict(tic=tic, n=n, nfake=F, real_dchi2_grid=real_dchi, bestP_grid=bestP_real,
                         fake_median=float(np.median(dchiF)), fake_p95=float(np.percentile(dchiF, 95)),
                         fake_max=float(dchiF.max()), n_ge=int(np.sum(dchiF >= real_dchi)), p=p))
        pd.DataFrame(rows).to_csv(TEAM / "knh_speed_fakes_summary.csv", index=False)


if __name__ == "__main__":
    main()
