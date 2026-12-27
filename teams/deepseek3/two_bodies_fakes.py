"""Parametric 500-fake test for adding a second orbit to the one-orbit model.

Each fake series holds the best one-orbit (plus quadratic clock baseline)
model and Gaussian noise with the measured per-dataset scatter.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd

from two_bodies_joint import (
    TICS, TEAM, fit_one, fit_two_from, load_all, predictions, profile, sort_orbits,
)

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=500)
ap.add_argument("--max-nfev", type=int, default=800)
args = ap.parse_args()

cl = pd.read_csv(TEAM / "two_bodies_clock_subsets.csv", dtype={"tic": str})
cl = cl[cl.subset == "TESS_g"].set_index("tic")
sm = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
ared = {"130734172": .8620116793, "380393525": 1.6409838277, "351246771": .5215567152}
best = json.loads((TEAM / "two_bodies_best.json").read_text())
data = load_all()
rows = []
for tic in TICS:
    d = data[tic]
    sc = (max(1, cl.loc[tic, "red_chi2_orb"]) ** .5,
          max(1, sm.loc[tic, "chi2red"]) ** .5,
          max(1, ared[tic]) ** .5)
    x1 = np.array(best[tic]["M1_quad"]["x"])
    x2 = np.array(best[tic]["M2_quad"]["x"])
    ts_obs = best[tic]["M1_quad"]["chi2"] - best[tic]["M2_quad"]["chi2"]
    mu_c, mu_r, mu_a = predictions(d, x1, sc, True)
    rng = np.random.default_rng(44900 + int(tic) % 10000)
    vals = []
    t0 = time.time()
    for b in range(args.n):
        df = d.copy()
        df["yc"] = mu_c + rng.normal(0, d["sc"] * sc[0])
        df["vr"] = mu_r + rng.normal(0, d["sr"] * sc[1])
        df["wa"] = mu_a + rng.normal(0, d["sa"] * sc[2])
        try:
            z1, c1, r1 = fit_one(df, starts=[x1], scales=sc, quad_clock=True)
            z2, c2, r2 = fit_two_from(df, x2, scales=sc, quad_clock=True,
                                      max_nfev=args.max_nfev)
            z2 = sort_orbits(z2)
            vals.append((c1 - c2, c1, c2, r1.success, r2.success, *z2))
        except Exception as exc:
            print("FAIL", tic, b, repr(exc)[:160], flush=True)
            vals.append((np.nan, np.nan, np.nan, False, False, *([np.nan] * 6)))
        if (b + 1) % 25 == 0:
            a = np.array(vals)[:, 0]
            print(tic, b + 1, "p_sofar", np.mean(a >= ts_obs), "time", round(time.time() - t0, 1),
                  flush=True)
    a = np.array(vals)
    p = float(np.mean(a[:, 0] >= ts_obs))
    print("RESULT", tic, "n", args.n, "obs", ts_obs, "p", p,
          "fake median/p95/max", np.nanmedian(a[:, 0]), np.nanpercentile(a[:, 0], 95),
          np.nanmax(a[:, 0]), "time", round(time.time() - t0, 1), flush=True)
    cols = ["dchi2", "chi2_m1", "chi2_m2", "ok_m1", "ok_m2",
            "lnP1", "e1", "phi1", "lnP2", "e2", "phi2"]
    pd.DataFrame(a, columns=cols).to_csv(TEAM / f"two_bodies_fakes_{tic}.csv", index=False)
    rows.append(dict(tic=tic, n=args.n, observed_dchi2=ts_obs, fake_p=p,
                     fake_median=float(np.nanmedian(a[:, 0])),
                     fake_p95=float(np.nanpercentile(a[:, 0], 95)),
                     fake_max=float(np.nanmax(a[:, 0]))))
pd.DataFrame(rows).to_csv(TEAM / "two_bodies_fakes_summary.csv", index=False)
