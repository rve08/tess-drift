"""Try two-orbit joint starts from the prior one-orbit speed/clock solutions."""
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
ar = {"130734172": .8620116793, "380393525": 1.6409838277, "351246771": .5215567152}
data = load_all()
startspec = {
    "130734172": (920.7397703680995, "speed", 4464.483747887663, "clock"),
    "380393525": (1546.3277460592806, "clock", 3943.913837263974, "speed"),
    "351246771": (1650.4080419871575, "clock", 1876.2342075581707, "speed"),
}
for tic in TICS:
    d = data[tic]
    sc = (max(1, cm.loc[tic, "chi2red_orb"]) ** .5,
          max(1, sm.loc[tic, "chi2red"]) ** .5,
          max(1, ar[tic]) ** .5)
    P1, src1, P2, src2 = startspec[tic]
    ps = sm.loc[tic]
    cc = cm.loc[tic]
    phi_s = (-2 * np.pi * (float(ps.t_peri) - TREF) / float(ps.P)) % (2 * np.pi)
    phi_c = (-2 * np.pi * (float(cc.t_peri_near) - TREF) / float(cc.P_out)) % (2 * np.pi)
    e_s = float(ps.e); e_c = float(cc.e)
    phi1 = phi_s if src1 == "speed" else phi_c
    phi2 = phi_s if src2 == "speed" else phi_c
    e1 = e_s if src1 == "speed" else e_c
    e2 = e_s if src2 == "speed" else e_c
    # sensible starts: each orbit takes shape from the data where its period appears
    cand = []
    for e1, phi1, e2, phi2 in [
        (e1, phi1, e2, phi2),
        (e2, phi2, e1, phi1),
        (min(e1, .75), phi1, min(e2, .75), phi2),
        (.45, phi1, .45, phi2),
        (.2, phi1, .5, phi2),
    ]:
        cand.append(np.array([np.log(P1), e1, phi1, np.log(P2), e2, phi2]))
    print("\n", tic, "P pair", P1, P2, "start candidates", len(cand), flush=True)
    best = None
    for i, x0 in enumerate(cand):
        t0 = time.time()
        try:
            x, ch, rr = fit_two_from(d, x0, scales=sc, max_nfev=1500)
            x = sort_orbits(x)
            if best is None or ch < best[0]:
                best = (ch, x)
            print(i, "chi2", round(ch, 1), "params", parameters(x), "time", round(time.time() - t0, 1),
                  "ok", rr.success, flush=True)
        except Exception as exc:
            print(i, "FAIL", repr(exc)[:200], flush=True)
    ch, x = best
    print("BEST", tic, ch, parameters(x), profile(d, x, sc)[2], flush=True)
