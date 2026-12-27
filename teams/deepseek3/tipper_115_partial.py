"""51-ds3-b: supplementary single-eclipse widths for TIC 115396972 S80/S81
(the sectors missing the other eclipse).  Not part of the pre-set verdict rule.
"""
from __future__ import annotations
import pathlib
import sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tipper_widths as tw

D = tw.D
tic = "115396972"
g = pd.read_csv(D / "gaia_eb.csv", dtype={"source_id": str}).set_index("source_id").loc[tw.GAIA[tic]]
P = 1.0 / float(g.frequency); freq = float(g.frequency); tref = float(g.reference_time)
pp, ps = tw.PHASES[tic]; durs = (float(g.derived_primary_ecl_duration), float(g.derived_secondary_ecl_duration))
rows = []
for sec, which in [(80, "s"), (81, "p")]:
    z = np.load(D / "tess" / f"{tic}_{sec}.npz")
    t = z["t"]; f = z["f"]; ok = np.isfinite(f) & (f > 0)
    t = t[ok]; f = f[ok] / np.median(f[ok]); ph = ((t - tref) * freq) % 1.0
    out = (np.abs(tw.cd(ph - pp)) > 0.8 * durs[0]) & (np.abs(tw.cd(ph - ps)) > 0.8 * durs[1])
    cols = [np.ones(len(t))]
    for k in range(1, 3):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    X = np.column_stack(cols); b = np.linalg.lstsq(X[out], f[out], rcond=None)[0]; r = f - X @ b
    c = pp if which == "p" else ps; dw = durs[0] if which == "p" else durs[1]
    win = np.abs(tw.cd(ph - c)) < min(.16, max(.07, 2.2 * dw)); d = tw.cd(ph[win] - c); rr = r[win]
    A0 = np.clip(-np.percentile(rr, 1), .002, .5); i0 = d[np.argmin(rr)]
    x0 = [A0, max(.002, .55 * dw), 2.5, i0]; lo = [.001, .001, 1.1, -.05]; hi = [1.2, .25, 8, .05]
    res = least_squares(lambda q: -(q[0] * np.exp(-np.abs((d - q[3]) / q[1]) ** q[2])) - rr,
                        x0, bounds=(lo, hi), x_scale="jac", max_nfev=500)
    A, h, pw, off = res.x
    fw = 2 * h * np.log(2) ** (1 / pw) * P * 24
    rows.append(dict(tic=tic, sector=sec, eclipse=which, depth_flux=A, fwhm_h=fw, p=pw,
                     rms=float(np.sqrt(np.mean(res.fun ** 2))), n=int(win.sum()),
                     tmid=float(np.mean(t)), note="other eclipse not covered; supplementary only"))
    print(rows[-1])
pd.DataFrame(rows).to_csv(pathlib.Path(__file__).resolve().parent / "tipper_115396972_partial.csv", index=False)
