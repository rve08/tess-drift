"""Try two-orbit starts using the current g+TESS clock and astrometry fits."""
from __future__ import annotations

import itertools
import time

import numpy as np
import pandas as pd

from two_bodies_joint import (
    TICS, TREF, TEAM, fit_two_from, load_all, parameters, profile, sort_orbits,
)

cm = pd.read_csv(TEAM / "new_hidden_clock_models.csv", dtype={"tic": str}).set_index("tic")
sm = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
cl = pd.read_csv(TEAM / "two_bodies_clock_subsets.csv", dtype={"tic": str})
cl = cl[cl.subset == "TESS_g"].set_index("tic")
ar = {"130734172": (976.8319388242414, 0.3524879909044385, -2.0176987230821037),
      "380393525": (1968.763159673323, 0.7397690417412981, 5.622581420781063),
      "351246771": (1721.8625895305352, 0.3985781342873624, 4.36870389292469)}
ared = {"130734172": .8620116793, "380393525": 1.6409838277, "351246771": .5215567152}
data = load_all()

for tic in TICS:
    d = data[tic]
    sc = (max(1, cl.loc[tic, "red_chi2_orb"]) ** .5,
          max(1, sm.loc[tic, "chi2red"]) ** .5,
          max(1, ared[tic]) ** .5)
    ps = sm.loc[tic]; cc = cl.loc[tic]; aa = ar[tic]
    phi_s = (-2 * np.pi * (float(ps.t_peri) - TREF) / float(ps.P)) % (2 * np.pi)
    # clock subset filename uses phi at TREF already
    items = [
        dict(src="speed", P=float(ps.P), e=float(ps.e), phi=float(phi_s)),
        dict(src="clock", P=float(cc.P), e=float(cc.e), phi=float(cc.phi) % (2 * np.pi)),
        dict(src="astro", P=float(aa[0]), e=float(aa[1]), phi=float(aa[2]) % (2 * np.pi)),
    ]
    print("\n", tic, "single fits", items, "scales", sc, flush=True)
    best = None
    for a, b in itertools.combinations(items, 2):
        # sort by period
        if a["P"] > b["P"]:
            a, b = b, a
        for e_scale in [1.0, .7]:
            x0 = np.array([np.log(a["P"]), min(.89, a["e"] * e_scale), a["phi"],
                           np.log(b["P"]), min(.89, b["e"] * e_scale), b["phi"]])
            t0 = time.time()
            try:
                x, ch, rr = fit_two_from(d, x0, scales=sc, max_nfev=1800)
                x = sort_orbits(x)
                if best is None or ch < best[0]:
                    best = (ch, x)
                print(a["src"], b["src"], "es", e_scale, "chi2", round(ch, 1),
                      [(round(p["P"], 1), round(p["e"], 3), round(p["phi"], 2)) for p in parameters(x)],
                      "ok", rr.success, "sec", round(time.time() - t0, 1), flush=True)
            except Exception as exc:
                print("FAIL", a["src"], b["src"], repr(exc)[:200], flush=True)
    print("BEST", tic, best[0], parameters(best[1]), "parts", profile(d, best[1], sc)[2], flush=True)
