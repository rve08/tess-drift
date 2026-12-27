"""Extra 500-permutation diagnostics for the nine speed fits (addendum 1).

For each star:
 A. raw permutation: permute raw speeds among times; recompute const/line/parabola/orbit;
    record dchi2_QP, S_QP=(Q-O)/Q, S_CO=(C-O)/C, S_LO=(L-O)/L.
 B. parabola-residual null: fit parabola; permute standardized residuals among times; add back to parabola curve;
    recompute parabola and orbit; record dchi2_QP.
Adds columns to speeds_nine.csv and writes speeds9_shuffle_extra.npz.
"""
from __future__ import annotations

import pathlib
import time

import numpy as np
import pandas as pd

import speeds9_fit as SF

TEAM = pathlib.Path(__file__).resolve().parent
CSV = TEAM / "speeds_nine.csv"
N_SHUF = 500


def lin_chi2(v, w, D0, D1, D2):
    out = []
    for D in (D0, D1, D2):
        y = v * w
        c, *_ = np.linalg.lstsq(D, y, rcond=None)
        r = y - D @ c
        out.append(float(r @ r))
    return out


def main():
    d = pd.read_csv(CSV)
    extra_rows = []
    store = {}
    for idx, row in d.iterrows():
        tic = str(int(row["tic"]))
        print(f"=== {tic} ===", flush=True)
        q = SF.load_rv(tic)
        t = q["t"].to_numpy(float); v = q["v"].to_numpy(float); s = q["s"].to_numpy(float)
        n = len(t); tref = t.min(); span = t.max() - t.min()
        w = 1.0 / s
        tau = (t - tref) / span
        D0 = w[:, None]
        D1 = np.column_stack([w, tau * w])
        D2 = np.column_stack([w, tau * w, tau**2 * w])
        # use stored real values to keep consistent
        chiC = float(row["chi2_const"]); chiL = float(row["chi2_line"]); chiQ = float(row["chi2_par"])
        chiO = float(row["chi2_orbit"])
        S_QP = (chiQ - chiO) / chiQ
        S_CO = (chiC - chiO) / chiC
        S_LO = (chiL - chiO) / chiL
        dchi2_obs = chiQ - chiO

        # fit parabola coefficients for residual null
        y = v * w
        c2, *_ = np.linalg.lstsq(D2, y, rcond=None)
        mQ = D2 @ c2 / w  # v units
        z = (v - mQ) / s

        rng = np.random.default_rng(20261225 + int(tic) + 777)
        raw_d = np.empty(N_SHUF); raw_SQ = np.empty(N_SHUF)
        raw_SC = np.empty(N_SHUF); raw_SL = np.empty(N_SHUF)
        res_d = np.empty(N_SHUF)
        t0 = time.time()
        for k in range(N_SHUF):
            perm = rng.permutation(n)
            vp = v[perm]
            c_, l_, q_ = lin_chi2(vp, w, D0, D1, D2)
            b, _, _, _, _ = SF.best_stretched_grid(t, vp, s, tref, span)
            ob = SF.refine_orbit(t, vp, s, b, tref, span)
            o_ = ob["chi2"]
            raw_d[k] = q_ - o_
            raw_SQ[k] = (q_ - o_) / q_
            raw_SC[k] = (c_ - o_) / c_
            raw_SL[k] = (l_ - o_) / l_
            # residual null
            vp2 = mQ + z[perm] * s
            c2_, l2_, q2_ = lin_chi2(vp2, w, D0, D1, D2)
            b2, _, _, _, _ = SF.best_stretched_grid(t, vp2, s, tref, span)
            ob2 = SF.refine_orbit(t, vp2, s, b2, tref, span)
            res_d[k] = q2_ - ob2["chi2"]
            if (k + 1) % 100 == 0:
                print(f"  {k+1}/{N_SHUF} {time.time()-t0:.0f}s", flush=True)
        row_out = dict(
            tic=tic,
            S_par_obs=float(S_QP), S_const_obs=float(S_CO), S_line_obs=float(S_LO),
            p_shuf_raw_S_par=float((1 + (raw_SQ >= S_QP).sum()) / (1 + N_SHUF)),
            p_shuf_raw_S_const=float((1 + (raw_SC >= S_CO).sum()) / (1 + N_SHUF)),
            p_shuf_raw_S_line=float((1 + (raw_SL >= S_LO).sum()) / (1 + N_SHUF)),
            n_shuf_raw_S_ge=int((raw_SQ >= S_QP).sum()),
            p_shuf_resid_par=float((1 + (res_d >= dchi2_obs - 1e-9).sum()) / (1 + N_SHUF)),
            n_shuf_resid_ge=int((res_d >= dchi2_obs - 1e-9).sum()),
            shuf_resid_dchi2_med=float(np.median(res_d)),
            shuf_resid_dchi2_p95=float(np.percentile(res_d, 95)),
            shuf_resid_dchi2_max=float(res_d.max()),
            shuf_raw_S_par_p95=float(np.percentile(raw_SQ, 95)),
            shuf_raw_S_par_max=float(raw_SQ.max()),
            shuf_raw_dchi2_p95=float(np.percentile(raw_d, 95)),
            shuf_raw_dchi2_max=float(raw_d.max()),
            n_shuf_extra=int(N_SHUF),
        )
        extra_rows.append(row_out)
        store[tic] = dict(raw_d=raw_d, raw_SQ=raw_SQ, raw_SC=raw_SC, raw_SL=raw_SL, res_d=res_d)
        np.savez(TEAM / f"speeds9_shuf_extra_{tic}.npz", **store[tic])
        print(f"  S_QP={S_QP:.3f} p_raw_S={row_out['p_shuf_raw_S_par']:.4f} "
              f"p_resid={row_out['p_shuf_resid_par']:.4f} (med_res={row_out['shuf_resid_dchi2_med']:.1f})", flush=True)

    ex = pd.DataFrame(extra_rows)
    out = d.merge(ex, on="tic", how="left")
    out.to_csv(CSV, index=False)
    print("merged into", CSV, "rows", len(out), flush=True)


if __name__ == "__main__":
    main()
