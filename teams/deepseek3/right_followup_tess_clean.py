"""Short-cadence (<=600 s) TESS clock fits for the best five."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

import right_followup_tess_timing as tt

TEAM = pathlib.Path(__file__).resolve().parent
oc = pd.read_csv(TEAM / "right_followup_tess_oc.csv", dtype={"source_id": str})
v = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_orbits.csv",
                dtype={"source_id": str}).set_index("source_id")
r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str}).set_index("source_id")


def fit(d, o, sid, cols):
    x = d.tmid.to_numpy()
    y = d.oc_s.to_numpy()
    sig = d.oc_err_s.to_numpy()
    P, e = float(o.period), float(o.eccentricity)
    tp = 936.875 + float(o.t_periastron)
    omega, inc = float(o.arg_periastron), float(o.inclination)
    aAU = float(o.semi_major_axis) / float(r.loc[sid, "plx_c"])
    K = tt.K0 * aAU * np.sin(np.radians(inc))
    gr = tt.kepler_g(x, P, e, tp, omega, inc)
    t = (x - x.mean()) / 365.25
    X = np.column_stack([np.ones(len(x)), t, t * t] + ([gr] if "g" in cols else []))
    W = 1 / sig ** 2
    par = np.linalg.lstsq(X * np.sqrt(W[:, None]), y * np.sqrt(W), rcond=None)[0]
    chi = float(np.sum(W * (y - X @ par) ** 2))
    dof = max(1, len(x) - X.shape[1])
    red = chi / dof
    out = dict(n=len(x), chi2=chi, dof=dof, red=red, K=K)
    if "g" in cols:
        cov = np.linalg.inv(X.T @ (W[:, None] * X))
        out["scale"] = float(par[-1] / K)
        out["scale_inflated_err"] = float(np.sqrt(cov[-1, -1]) * np.sqrt(red) / K)
    return out


allout = {}
for sid, d in oc.groupby("source_id"):
    o = v.loc[sid]
    allout[sid] = {}
    for label, dd in [("all_cadences", d), ("le600s", d[d.exptime <= 600])]:
        allout[sid][label] = {
            "linear_only": fit(dd, o, sid, ""),
            "linear_plus_lt": fit(dd, o, sid, "g"),
            "quadratic_only": fit(dd, o, sid, "quad"),
            "quadratic_plus_lt": fit(dd, o, sid, "quadg"),
        }
(TEAM / "right_followup_tess_timing_clean.json").write_text(json.dumps(allout, indent=1))
for sid, vv in allout.items():
    print(sid)
    for lab, z in vv.items():
        print(" ", lab, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in z["quadratic_plus_lt"].items()},
              "| quad only red", round(z["quadratic_only"]["red"], 1))
