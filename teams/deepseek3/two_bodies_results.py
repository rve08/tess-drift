"""Final one-/two-orbit joint fits for TIC 130734172, 380393525, 351246771."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from two_bodies_joint import (
    TICS, TEAM, fit_one, fit_two_from, load_all, parameters, profile, sort_orbits,
)

cl = pd.read_csv(TEAM / "two_bodies_clock_subsets.csv", dtype={"tic": str})
cl = cl[cl.subset == "TESS_g"].set_index("tic")
sm = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
ared = {"130734172": .8620116793, "380393525": 1.6409838277, "351246771": .5215567152}
data = load_all()

# Starting values from the broad scans in two_bodies_joint / explore3.
x1lin = {
    "130734172": np.array([np.log(952.9355180865756), .40361264270691194, 4.8110734058156694]),
    "380393525": np.array([np.log(2744.694474421507), .705142779972564, 4.118218929225172]),
    "351246771": np.array([np.log(1757.2925348525268), .48852862914245265, -2.225675920149006]),
}
x1q = {
    "130734172": np.array([np.log(969.2272624529686), .38206032557774255, 4.3868429610802435]),
    "380393525": np.array([np.log(2893.818123219733), .6972725944397138, 3.9141911005732317]),
    "351246771": np.array([np.log(1819.6766393437492), .39375682931633366, 4.015249281641245]),
}
x2lin = {
    "130734172": np.array([np.log(968.2173796962126), .36014951683893964, 4.4317693860459455,
                           np.log(6000.), .25555733179848644, 4.9383788254808385]),
    "380393525": np.array([np.log(1593.2170592731475), .8999999989266046, 2.6804543558830605,
                           np.log(2075.26369145887), .6913013293313237, 5.40789259873632]),
    "351246771": np.array([np.log(1890.0343113971182), .4405899293888129, 3.7093834573004885,
                           np.log(1890.2234251892164), .4406733669379121, 3.709510723939238]),
}
x2q = {
    "130734172": np.array([np.log(967.2599613542787), .36064782200632123, 4.436823125303746,
                           np.log(5999.999999988272), .318216172634166, 3.416264564905689]),
    "380393525": np.array([np.log(1591.7036556019996), .8999999999832305, 2.682872140337237,
                           np.log(2067.2802476152983), .6922519900762216, 5.4292787685560056]),
    "351246771": np.array([np.log(1889.9395612296084), .44056455702115, 3.7105040781048566,
                           np.log(1890.022640626921), .4406017190874359, 3.710559338505221]),
}

rows = []
best = {}
for tic in TICS:
    d = data[tic]
    sc = (max(1, cl.loc[tic, "red_chi2_orb"]) ** .5,
          max(1, sm.loc[tic, "chi2red"]) ** .5,
          max(1, ared[tic]) ** .5)
    N = len(d["tc"]) + len(d["tr"]) + len(d["ta"])
    results = {}
    for name, xstart, quad, kind in [
        ("M1_linear", x1lin[tic], False, 1),
        ("M1_quad", x1q[tic], True, 1),
        ("M2_linear", x2lin[tic], False, 2),
        ("M2_quad", x2q[tic], True, 2),
    ]:
        if kind == 1:
            x, ch, rr = fit_one(d, starts=[xstart], scales=sc, quad_clock=quad)
        else:
            x, ch, rr = fit_two_from(d, xstart, scales=sc, quad_clock=quad, max_nfev=3000)
            x = sort_orbits(x)
        parts = profile(d, x, sc, quad)[2]
        k = 30 + int(quad) + (11 if kind == 2 else 0)
        bic = ch + k * np.log(N)
        rec = dict(tic=tic, kind=kind, baseline="quadratic" if quad else "linear",
                   N=N, k=k, chi2=ch, BIC=bic, parts_clock=parts[0], parts_rv=parts[1],
                   parts_astro=parts[2])
        ps = parameters(x)
        for j, p in enumerate(ps):
            rec[f"P{j+1}"] = p["P"]; rec[f"e{j+1}"] = p["e"]; rec[f"phi{j+1}"] = p["phi"]
        rows.append(rec)
        results[name] = dict(x=x.tolist(), chi2=ch, k=k, BIC=bic, parts=parts)
        print(tic, name, "chi2", round(ch, 2), "k", k, "BIC", round(bic, 1), ps,
              "parts", np.round(parts, 1), flush=True)
    best[tic] = results

out = pd.DataFrame(rows)
out.to_csv(TEAM / "two_bodies_model_comparison.csv", index=False)
(TEAM / "two_bodies_best.json").write_text(json.dumps(best, indent=2), encoding="utf-8")

# Convenience deltas for the report.
for tic in TICS:
    sub = out[out.tic == tic]
    for base in ["linear", "quadratic"]:
        one = sub[(sub.baseline == base) & (sub.kind == 1)].iloc[0]
        two = sub[(sub.baseline == base) & (sub.kind == 2)].iloc[0]
        print(tic, base, "dchi2(2-1)", round(one.chi2 - two.chi2, 2),
              "dBIC(2-1)", round(two.BIC - one.BIC, 2))
