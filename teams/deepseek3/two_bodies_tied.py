"""Check the physical light-time / RV amplitude relation (common C,D)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from two_bodies_joint import (
    TICS, TEAM, basis_clock, design_astro, design_clock, load_all, sort_orbits,
)
from two_bodies_lib import basis_rv, wls

cl = pd.read_csv(TEAM / "two_bodies_clock_subsets.csv", dtype={"tic": str})
cl = cl[cl.subset == "TESS_g"].set_index("tic")
sm = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
ared = {"130734172": .8620116793, "380393525": 1.6409838277, "351246771": .5215567152}
best = json.loads((TEAM / "two_bodies_best.json").read_text())
D = load_all()
CKMS = 299792.458


def tied_design(d, x, quad, sign=1):
    m = len(x) // 3
    nc = len(d["tc"]); nr = len(d["tr"]); na = len(d["ta"])
    # clock block: baselines + shared C,D columns
    cbase = design_clock(d, np.array([]), quad) if False else np.column_stack(
        [np.ones(nc), d["trend"], d["ist"]] + ([d["trend"] ** 2] if quad else [])
    )
    rbase = np.column_stack([np.ones(nr), d["Xinner"]])
    abase = design_astro(d, np.array([]))
    cb = [cbase, np.zeros((nc, rbase.shape[1] + abase.shape[1]))]
    rb = [np.zeros((nr, cbase.shape[1])), rbase, np.zeros((nr, abase.shape[1]))]
    ab = [np.zeros((na, cbase.shape[1] + rbase.shape[1])), abase]
    clock_orb = []
    rv_orb = []
    astro_orb = []
    for j in range(m):
        P, e, phi = np.exp(x[3 * j]), x[3 * j + 1], x[3 * j + 2]
        bc = basis_clock(d["tc"], P, e, phi)  # cosE-e, sqrt(1-e2) sinE
        br = basis_rv(d["tr"], P, e, phi)     # cosE/den, sinE/den
        pref = 2 * np.pi * CKMS / (P * 86400.0)
        # coefficient of C maps to -pref*S ; coefficient of D maps to +pref*sqrt* C
        linked = sign * np.column_stack([-pref * br[:, 1], pref * np.sqrt(1 - e * e) * br[:, 0]])
        ba = design_astro(d, np.array([np.log(P), e, phi]))[:, 5:9] if False else None
        # Four Thiele-Innes columns for this orbit alone.
        E = basis_clock(d["ta"], P, e, phi)
        xx = E[:, 0]; yy = E[:, 1]
        s = np.sin(np.radians(d["psia"])); c = np.cos(np.radians(d["psia"]))
        ba = np.column_stack([xx * s, xx * c, yy * s, yy * c])
        clock_orb.append(np.column_stack([np.zeros(nc), np.zeros(nc)]))
        clock_orb[-1] = np.column_stack([bc[:, 0], bc[:, 1]])
        rv_orb.append(linked)
        astro_orb.append(ba)

    blocks = []
    # Baselines block: clock | rv | astro, zeros elsewhere
    B = np.zeros((nc + nr + na, cbase.shape[1] + rbase.shape[1] + abase.shape[1]))
    B[:nc, :cbase.shape[1]] = cbase
    B[nc:nc + nr, cbase.shape[1]:cbase.shape[1] + rbase.shape[1]] = rbase
    B[nc + nr:, cbase.shape[1] + rbase.shape[1]:] = abase
    blocks.append(B)
    for j in range(m):
        O = np.zeros((nc + nr + na, 6))
        O[:nc, 0:2] = clock_orb[j]
        O[nc:nc + nr, 0:2] = rv_orb[j]
        O[nc + nr:, 2:6] = astro_orb[j]
        blocks.append(O)
    return np.column_stack(blocks)


def profile_tied(d, x, sc, quad, sign=1):
    X = tied_design(d, x, quad, sign)
    y = np.r_[d["yc"], d["vr"], d["wa"]]
    s = np.r_[d["sc"] * sc[0], d["sr"] * sc[1], d["sa"] * sc[2]]
    ch, q, r = wls(X, y, s)
    return ch, r, q


def fit_from(d, x0, sc, quad, sign=1):
    def res(x):
        X = tied_design(d, x, quad, sign)
        y = np.r_[d["yc"], d["vr"], d["wa"]]
        s = np.r_[d["sc"] * sc[0], d["sr"] * sc[1], d["sa"] * sc[2]]
        q = np.linalg.lstsq(X / s[:, None], y / s, rcond=None)[0]
        return (y - X @ q) / s
    lo = [np.log(20), 0, -2 * np.pi] * (len(x0) // 3)
    hi = [np.log(6000), .9, 4 * np.pi] * (len(x0) // 3)
    x0 = np.minimum(np.maximum(x0, np.array(lo) + 1e-9), np.array(hi) - 1e-9)
    rr = least_squares(res, x0, bounds=(lo, hi), max_nfev=2000,
                       ftol=1e-12, xtol=1e-12, gtol=1e-12, x_scale="jac")
    return rr.x, float(rr.fun @ rr.fun), rr


rows = []
best_tied = {}
for tic in TICS:
    d = D[tic]
    sc = (max(1, cl.loc[tic, "red_chi2_orb"]) ** .5,
          max(1, sm.loc[tic, "chi2red"]) ** .5,
          max(1, ared[tic]) ** .5)
    for mod in ["M1_linear", "M1_quad", "M2_linear", "M2_quad"]:
        x0 = np.array(best[tic][mod]["x"])
        quad = "quad" in mod
        vals = []
        best_here = None
        for sign in (1, -1):
            x, ch, rr = fit_from(d, x0, sc, quad, sign)
            vals.append((sign, float(ch)))
            X = tied_design(d, x, quad, sign)
            y = np.r_[d["yc"], d["vr"], d["wa"]]
            s = np.r_[d["sc"] * sc[0], d["sr"] * sc[1], d["sa"] * sc[2]]
            _, q, _ = wls(X, y, s)
            nb = (3 + int(quad)) + (1 + d["Xinner"].shape[1]) + 5
            ks = []
            m = len(x) // 3
            for j in range(m):
                C, Dcoef = q[nb + 6 * j], q[nb + 6 * j + 1]
                P, e = np.exp(x[3 * j]), x[3 * j + 1]
                pref = 2 * np.pi * CKMS / (P * 86400.0)
                ks.append(float(pref * np.sqrt(C * C + Dcoef * Dcoef * (1 - e * e))))
            for j, kk in enumerate(ks):
                rows.append(dict(tic=tic, model=mod, sign=sign, chi2=float(ch), K_kms=kk,
                                 P=np.exp(x[3 * j]), e=x[3 * j + 1], phi=x[3 * j + 2]))
            if best_here is None or ch < best_here[0]:
                best_here = (float(ch), x, sign, rr, ks)
        ch, x, sign, rr, ks = best_here
        best_tied.setdefault(tic, {})[mod] = dict(x=x.tolist(), sign=sign, chi2=float(ch), K_kms=ks)
        print(tic, mod, "tied chi2 +/-", [(s, round(c, 1)) for s, c in vals],
              "untied", round(best[tic][mod]["chi2"], 1), "best sign", sign, "K", np.round(ks, 2), flush=True)

pd.DataFrame(rows).to_csv(TEAM / "two_bodies_tied_results.csv", index=False)
(TEAM / "two_bodies_tied_best.json").write_text(json.dumps(best_tied, indent=2), encoding="utf-8")
