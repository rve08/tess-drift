"""Sensitivity of TIC 380393525 clock fit to dropping the suspect V band."""
import pathlib

import numpy as np
import pandas as pd

import new_hidden_clock_orbit as O
import new_hidden_clock_models as M

TEAM = pathlib.Path(__file__).resolve().parent
d = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
for label, sel in [("g_only", (d.tic == "380393525") & (d.band != "V")),
                   ("V_only", (d.tic == "380393525") & (d.band == "V")),
                   ("TESS_only", (d.tic == "380393525") & (d.instrument == "TESS"))]:
    g = d[sel].sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.values.astype(float); y = g.delay_s.values.astype(float)
    sig = g.delay_err_s.values.astype(float); ist = (g.instrument.values == "TESS").astype(float)
    if len(g) < 4:
        print(label, "too few", len(g)); continue
    cl, cp, col, cop = O.fit_linear_models(t, y, sig, ist)
    grid, prep = O.orbit_grid_real(t, y, sig, ist, M.PGRID, M.EGRID, M.PHIGRID)
    starts = M.select_starts(grid, 12)
    refs = []
    for P0, e0, phi0, cg in starts:
        r = M.fit_orbit_refine(t, y, sig, ist, P0, e0, phi0)
        if r: refs.append(r)
    refs = sorted(refs, key=lambda r: r["chi2"])
    best = refs[0]; alt = None
    for r in refs[1:]:
        if abs(np.log(r["P"] / best["P"])) > 0.10:
            alt = r; break
    print(label, "n", len(g), "nAS", int((ist == 0).sum()), "nTESS", int(ist.sum()),
          "line", round(cl, 1), "par", round(cp, 1), "orb", round(best["chi2"], 1),
          "dchi2", round(cp - best["chi2"], 1), "P", round(best["P"], 1),
          "e", round(best["e"], 3), "phi", round(best["phi"], 3),
          "altP", round(alt["P"], 1) if alt else None,
          "alt_dchi2", round(alt["chi2"] - best["chi2"], 1) if alt else None, flush=True)
