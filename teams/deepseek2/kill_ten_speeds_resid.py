"""Post-hoc (labelled) parabola-residual permutation null for the kill-ten speed fits.

Same 500-fake protocol as the earlier speeds-nine addendum: permute the
standardized parabola residuals among visit times and rerun the full orbit
search.  Not part of RULE_kill_ten.md; reported separately.
"""
import pathlib
import sys
import time

import numpy as np
import pandas as pd

import speeds9_fit as SF

TEAM = pathlib.Path(__file__).resolve().parent
SF.CACHE = TEAM / "cache" / "kill_ten"
OUT = TEAM / "kill_ten_speeds_resid.csv"
N_SHUF = 500


def main():
    only = sys.argv[1:]
    d = pd.read_csv(TEAM / "kill_ten_speeds.csv")
    d["tic"] = d.tic.astype(str)
    have = pd.read_csv(OUT) if OUT.exists() and OUT.stat().st_size else pd.DataFrame()
    done = set(have.tic.astype(str)) if len(have) else set()
    rows = have.to_dict("records") if len(have) else []
    for _, row in d.iterrows():
        tic = row.tic
        if only and tic not in only:
            continue
        if tic in done:
            continue
        q = SF.load_rv(tic)
        t = q.t.to_numpy(float); v = q.v.to_numpy(float); s = q.s.to_numpy(float)
        n = len(t); tref = t.min(); span = t.max() - t.min()
        w = 1.0 / s; tau = (t - tref) / span
        D2 = np.column_stack([w, tau * w, tau**2 * w])
        y = v * w
        c2, *_ = np.linalg.lstsq(D2, y, rcond=None)
        mQ = D2 @ c2 / w
        z = (v - mQ) / s
        rng = np.random.default_rng(20261226 + int(tic) + 777)
        res_d = np.empty(N_SHUF)
        t0 = time.time()
        for k in range(N_SHUF):
            vp2 = mQ + z[rng.permutation(n)] * s
            y2 = vp2 * w
            c2_, *_ = np.linalg.lstsq(D2, y2, rcond=None)
            r2 = y2 - D2 @ c2_
            q2_ = float(r2 @ r2)
            b2, _, _, _, _ = SF.best_stretched_grid(t, vp2, s, tref, span)
            ob2 = SF.refine_orbit(t, vp2, s, b2, tref, span)
            res_d[k] = q2_ - ob2["chi2"]
            if (k + 1) % 100 == 0:
                print(tic, k + 1, round(time.time() - t0, 1), flush=True)
        obs = float(row.dchi2_par)
        out = dict(tic=tic, dchi2_obs=obs, n_shuf=N_SHUF,
                   p_resid=float((1 + (res_d >= obs - 1e-9).sum()) / (1 + N_SHUF)),
                   n_resid_ge=int((res_d >= obs - 1e-9).sum()),
                   resid_med=float(np.median(res_d)), resid_p95=float(np.percentile(res_d, 95)),
                   resid_max=float(np.max(res_d)))
        rows.append(out)
        pd.DataFrame(rows).to_csv(OUT, index=False)
        print(tic, out, flush=True)


if __name__ == "__main__":
    main()
