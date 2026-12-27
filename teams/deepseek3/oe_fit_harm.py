"""57-ds3-a robustness check AFTER the frozen rule: add coherent harmonics at P
(cos/sin at P and P/2) to the baseline and refit the eclipse depths."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from oe_lib import D, P_FID, T0_FID, load_dataset, profile_avg, fit_sector  # noqa: E402


def model_h(theta, t, texp, tref):
    b0, b1, c1, s1, c2, s2, dp, hp, ds, hs, Tp, Ts, pp, ps = theta
    dt = t - tref
    ph = (t - T0_FID) / P_FID * 2 * np.pi
    y = b0 + b1 * dt + c1 * np.cos(ph) + s1 * np.sin(ph) + c2 * np.cos(2 * ph) + s2 * np.sin(2 * ph)
    y = y - dp * profile_avg(t, Tp, P_FID, texp, hp, pp)
    y = y - ds * profile_avg(t, Ts, P_FID, texp, hs, ps)
    return y


rows = []
for dataset in ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]:
    for sec in ([7, 34, 88, 111] if dataset.startswith("cut") else [7, 34, 88]):
        rec = load_dataset(dataset, sec)
        t = rec["t"]
        y = rec["flux"] / np.median(rec["flux"])
        texp = rec["texp"]
        out0, res0 = fit_sector(t, y, texp)
        th0 = res0.x
        tref = out0["tmid"]
        # theta0: [b0,b1,c1,s1,c2,s2, dp,hp,ds,hs,Tp,Ts,pp,ps]
        theta0 = np.array([th0[0], th0[1], 0, 0, 0, 0, th0[2], th0[3], th0[4], th0[5],
                           th0[6], th0[7], th0[8], th0[9]])
        lo = np.array([0.8, -0.02, -0.15, -0.15, -0.15, -0.15, 0.003, 0.005, 0.001, 0.005,
                       th0[6] - P_FID / 2, th0[7] - P_FID / 2, 1.2, 1.2])
        hi = np.array([1.2, 0.02, 0.15, 0.15, 0.15, 0.15, 0.75, 0.3, 0.65, 0.3,
                       th0[6] + P_FID / 2, th0[7] + P_FID / 2, 4.0, 4.0])
        res = least_squares(lambda th: model_h(th, t, texp, tref) - y, theta0,
                            bounds=(lo, hi), x_scale="jac", max_nfev=8000)
        th = res.x
        r = res.fun
        mask = np.ones(len(t), bool)
        for _ in range(2):
            rr = model_h(th, t, texp, tref) - y
            sig = 1.4826 * np.median(np.abs(rr - np.median(rr)))
            mask = np.abs(rr - np.median(rr)) < 5 * max(sig, 1e-6)
            res = least_squares(lambda thh: model_h(thh, t[mask], texp, tref) - y[mask], th,
                                bounds=(lo, hi), x_scale="jac", max_nfev=8000)
            th = res.x
            r = res.fun
        n = int(mask.sum())
        k = len(th)
        s2 = np.sum(r ** 2) / max(n - k, 1)
        cov = np.linalg.pinv(res.jac.T @ res.jac) * s2
        er = np.sqrt(np.maximum(np.diag(cov), 0))
        rows.append(dict(dataset=dataset, sector=sec, depth_p=th[6] / th[0], e_depth_p=er[6] / th[0],
                         depth_s=th[8] / th[0], e_depth_s=er[8] / th[0],
                         fwhm_p_h=2 * th[7] * 24, fwhm_s_h=2 * th[9] * 24,
                         rms=float(np.std(r)), c1=th[2], s1=th[3], c2=th[4], s2=th[5],
                         n=n, n_total=len(t), success=bool(res.success)))
        print(dataset, sec, "dp %.4f ds %.4f rms %.4f harm %.4f %.4f %.4f %.4f" %
              (th[6] / th[0], th[8] / th[0], np.std(r), th[2], th[3], th[4], th[5]), flush=True)
df = pd.DataFrame(rows)
df.to_csv(D / "fit_harm_results.csv", index=False)
print(df[["dataset", "sector", "depth_p", "depth_s", "fwhm_p_h", "fwhm_s_h", "rms", "c1", "s1", "c2", "s2"]].to_string(index=False))
