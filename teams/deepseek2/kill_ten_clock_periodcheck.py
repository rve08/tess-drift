"""Evaluate the phase-modulation gain at the speed lap for a finished clock entry."""
import json
import sys

import numpy as np

import kill_ten_clock as kc

tic = sys.argv[1] if len(sys.argv) > 1 else "51172131"
out = json.load(open(kc.TEAM / "kill_ten_clock.json"))[tic]
P = kc.PINS[tic]
periods_ref = {"tess": out.get("tess", {}).get("best_P"), "gaia": out.get("gaia", {}).get("best_P")}
for kind in ("tess", "gaia"):
    if kind not in out or "error" in out[kind]:
        continue
    if kind == "tess":
        t, y, g = kc.tess_arrays(tic)
        H = kc.TESS_H
    else:
        t, y, e = kc.gaia_arrays(tic)
        g = None
        H = kc.GAIA_H
    if g is None:
        g = np.zeros(len(t), int)
    for grp in np.unique(g):
        y[g == grp] -= np.median(y[g == grp])
    Xb, cb, s, resid = kc.base_design(t, y, P, H, g)
    Q = kc.qr_orth(Xb)
    chi2red = (resid @ resid) / (len(t) - Xb.shape[1])
    ps = np.array([out[kind]["best_P"], P, 309.97, 310.0])
    gg = kc.scan_gain(t, resid, s, Q, ps)
    print(kind, "chi2red", chi2red, "bestP", out[kind]["best_P"], "obs_gain", out[kind]["gain"])
    for p, v in zip(ps, gg):
        print("   P %.2f gain %.6g (xchi2red %.1f)" % (p, v, v / chi2red))
