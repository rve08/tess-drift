"""Primary/secondary timing and O-C for the two short leads, corrected QLP times."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import leads_ps_timing as lpt
import leads_timing as lt
import short_data as sd

TEAM = pathlib.Path(__file__).resolve().parent

STARS = {"249892331": 3.01618564, "143603179": 2.877686}


def get_template(tic, P, secs):
    shifts = {}
    for _ in range(3):
        template = lt.build_template(secs, P, shifts)
        for z in secs:
            r = lt.fit_shift(z, P, template, broad=0.08, ngrid=241)
            shifts[z["sector"]] = r["delta"]
    return template, shifts


if __name__ == "__main__":
    for tic in ("249892331", "143603179"):
        P = STARS[tic]
        secs = sd.load(tic, "QLP", repair=True)
        template, shifts = get_template(tic, P, secs)
        g, v = template
        # two strongest local minima separated by more than 0.15 cycle
        inds = []
        for i in range(len(v)):
            if v[i] < -0.02 and v[i] <= v[(i - 1) % len(v)] and v[i] <= v[(i + 1) % len(v)]:
                inds.append(i)
        inds = sorted(inds, key=lambda i: v[i])
        chosen = []
        for i in inds:
            if all(min(abs(g[i] - g[j]), 1 - abs(g[i] - g[j])) > 0.15 for j in chosen):
                chosen.append(i)
            if len(chosen) == 2:
                break
        chosen = sorted(chosen, key=lambda i: v[i])
        c1, c2 = g[chosen[0]], g[chosen[1]]
        print("\n=== TIC", tic, "P", P, "min phases", c1, c2, "depths", v[chosen[0]], v[chosen[1]])
        rows = []
        for z in secs:
            rp = lpt.fit_window_shift(z, P, template, c1, half=0.075,
                                      broad=0.02, guess=shifts[z["sector"]])
            rs = lpt.fit_window_shift(z, P, template, c2, half=0.075,
                                      broad=0.02, guess=shifts[z["sector"]])
            if rp is None or rs is None:
                continue
            # common cycle number from the whole-sector phase shift
            nrep = int(round(np.median(z["t"] / P - shifts[z["sector"]] - c1)))
            rows.append(dict(sector=z["sector"], nrep=nrep,
                             p_delta=rp["delta"], s_delta=rs["delta"],
                             p_err=rp["err"], s_err=rs["err"],
                             p_amp=rp["amp"], s_amp=rs["amp"],
                             p_rms=rp["rms"], s_rms=rs["rms"],
                             t_p=(nrep + c1 + rp["delta"]) * P,
                             t_s=(nrep + c2 + rs["delta"]) * P))
        r = pd.DataFrame(rows)
        print(r.round(6).to_string(index=False))
        r["p_err_s"] = r.p_err * r.p_rms * P * 86400
        r["s_err_s"] = r.s_err * r.s_rms * P * 86400
        r["p_err_scaled"] = r.p_err * r.p_rms
        r["s_err_scaled"] = r.s_err * r.s_rms
        r["separation_s"] = (r.s_delta - r.p_delta) * P * 86400
        r["separation_err_s"] = np.hypot(r.p_err_scaled, r.s_err_scaled) * P * 86400
        print("p/s timing errors (s):", np.round(r.p_err_s.values, 1), np.round(r.s_err_s.values, 1))
        print("separation errors (s):", np.round(r.separation_err_s.values, 1))
        print("separations (s):", np.round(r.separation_s.values, 1))
        # O-C relative to linear ephemeris per type, shared period
        for typ in ("p", "s"):
            t = r[f"t_{typ}"].to_numpy(float)
            nn = r.nrep.to_numpy(float)
            q, *_ = np.linalg.lstsq(np.c_[np.ones_like(nn), nn], t, rcond=None)
            oc = (t - (q[0] + q[1] * nn)) * 86400
            print(" ", typ, "linear P %.7f T0 %.5f oc_s %s" % (q[1], q[0], np.round(oc, 1)))
        r.to_csv(TEAM / f"short_{tic}_ps.csv", index=False)
        pd.DataFrame({"phase": g, "rel_flux_minus_1": v}).to_csv(
            TEAM / f"short_{tic}_template.csv", index=False)
