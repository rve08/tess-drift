"""Compare single-disc and dust-stream models on the same binned light curves."""
from __future__ import annotations
import numpy as np
import pandas as pd

import disc_model_fit as F
import disc_model_lib as D
import disc_model_stream as S


def front_mask(star):
    geo = F.GEO[star]
    if star == "B":
        return lambda phi: (geo.z(phi) < 0).astype(float)
    return lambda phi: (geo.z(phi) > 0).astype(float)


def single_bound_fits(star, data):
    front = front_mask(star)
    if star == "A":
        starts = [[0.8, 0.5, -0.55, .8], [0.8, 0.8, 0, .8]]
        b = F.RH[star]
        best = F.fit_single(star, data, b, b, front=front, starts=starts)
        return best
    # B: bound disc should fit the narrow fade
    starts = [[0.15, 0.14, 0.0, .40], [0.18, 0.15, 0.0, .35], [0.18, 0.18, 0.5, .35],
              [0.25, 0.2, 0.0, .4], [0.14, 0.12, -0.4, .5], [0.2, 0.12, 0.0, .5]]
    best = F.fit_single(star, data, F.RH[star], F.RH[star], front=front, starts=starts)
    return best


def single_free_fits(star, data):
    front = front_mask(star)
    if star == "A":
        starts = [[1.5, 1.0, -0.55, .8], [1.5, .6, -0.55, .8], [1.6, .3, -0.55, .9],
                  [1.45, 1.4, 0, .8], [1.4, .5, 0, .9], [2.0, 1.0, 0.2, .5]]
    else:
        starts = [[1.1, 1.0, 0, .10], [1.0, .5, 0, .2], [1.08, .8, 0, .1], [.5, .4, .0, .4],
                  [.2, .15, 0, .35], [.3, .12, 0, .5], [.7, .2, 0, .4]]
    return F.fit_single(star, data, 3.0, 3.0, front=front, starts=starts)


def main():
    rows = []
    for star in ["A", "B"]:
        data = F.binned_curve(star)
        N = len(data)
        chi0 = float((data.dmag.values / data.err.values).__pow__(2).sum())
        print("=" * 10, star, "N", N, "null chi2", round(chi0, 1))
        bb = single_bound_fits(star, data)
        bf = single_free_fits(star, data)
        for tag, res, k in [("single_bound", bb, 4), ("single_free", bf, 4)]:
            chi, p, sol = res
            print(tag, "chi2", round(chi, 1), "chi2red", round(chi / (N - k), 2), "k", k,
                  "BIC", round(chi + k * np.log(N), 1), "params", np.round(p, 3))
            rows.append(dict(star=star, model=tag, chi2=chi, N=N, k=k,
                             chi2red=chi / (N - k), bic=chi + k * np.log(N),
                             params=";".join(f"{v:.3f}" for v in p)))
        # stream fits
        if star == "A":
            starts = []
            for lag in [0.07, 0.0765, 0.08, 0.09]:
                for a, b, theta, tau in [(0.45, .35, 0., .85), (.5, .25, 0., .8), (.4, .4, .4, .8)]:
                    starts.append([lag, a, b, theta, tau])
            best = S.fit_stream(star, data, 1, [None], starts=starts)
            k = 5
        else:
            starts = []
            for l1 in [0.13, 0.15, 0.17]:
                for l2 in [0.29, 0.31, 0.33]:
                    for tau1, tau2 in [(.15, .25), (.2, .2), (.25, .15)]:
                        starts.append([0.0, .13, .12, 0., .40,
                                       l1, .30, .25, 0., tau1,
                                       l2, .55, .45, 0., tau2])
            best = S.fit_stream(star, data, 3, [0.0, None, None], starts=starts)
            k = 13
        if best:
            chi, p, sol = best
            print("stream chi2", round(chi, 1), "chi2red", round(chi / (N - k), 2), "k", k,
                  "BIC", round(chi + k * np.log(N), 1), "params", np.round(p, 3))
            rows.append(dict(star=star, model="stream", chi2=chi, N=N, k=k,
                             chi2red=chi / (N - k), bic=chi + k * np.log(N),
                             params=";".join(f"{v:.3f}" for v in p)))
        rows.append(dict(star=star, model="null", chi2=chi0, N=N, k=0, chi2red=chi0 / N,
                         bic=chi0, params=""))
    pd.DataFrame(rows).to_csv("disc_model_fit_table.csv", index=False)
    print("saved disc_model_fit_table.csv")


if __name__ == "__main__":
    main()
