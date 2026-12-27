import glob
import os

import numpy as np
import pandas as pd

d = pd.read_csv("teams/deepseek2/cache/darkdisc/dark_nss.csv")
row = d[d.source_id == 5404908173836312448].iloc[0]
print("control:", {k: row[k] for k in ["period", "inclination", "eccentricity",
                                        "semi_major_axis", "parallax", "teff", "logg"]})
e = pd.read_csv("teams/deepseek2/cache/darkdisc/epoch_135917659.csv")
print("epoch rows", len(e), "cols", e.columns.tolist()[:12])
e = e[(~e.variability_flag_g_reject) & (~e.rejected_by_photometry) &
      e.g_transit_flux.notna()].copy()
med = np.median(e.g_transit_flux)
e["phase"] = ((e.g_transit_time - row.t_periastron) / row.period) % 1
e["rel"] = e.g_transit_flux / med
faint = e[e.rel < 0.9].sort_values("g_transit_time")
print("N", len(e), "faint<.9", len(faint))
print(faint[["g_transit_time", "phase", "rel", "g_transit_flux_error"]].to_string(index=False))
if len(faint) > 1:
    print("phase range", faint.phase.min(), faint.phase.max(),
          "span days", ((faint.phase.max() - faint.phase.min()) % 1) * row.period)
for f in glob.glob("teams/deepseek2/cache/darkdisc/epoch/*.csv"):
    sid = os.path.basename(f).split(".")[0]
    if sid == "135917659":
        continue
    x = pd.read_csv(f)
    if len(x) == 0:
        continue
    x = x[(~x.variability_flag_g_reject) & (~x.rejected_by_photometry) &
          x.g_transit_flux.notna()]
    if len(x) == 0:
        print(sid, "no rows")
        continue
    rel = x.g_transit_flux / np.median(x.g_transit_flux)
    print(sid, "N", len(x), "minrel", round(rel.min(), 3), "n<.9", (rel < 0.9).sum())
