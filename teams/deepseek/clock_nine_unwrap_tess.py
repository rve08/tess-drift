"""Unwrap TESS sector delays modulo P/2 by continuity and compare with ASAS-SN."""
import numpy as np
import pandas as pd

d = pd.read_csv("teams/deepseek/clock_nine_oc.csv")
tgt = pd.read_csv("teams/deepseek/cache/clock_nine/targets_input.csv").set_index("tic")
out = []
for tic, g in d.groupby("tic"):
    P = float(tgt.loc[tic, "P_in"])
    h = P * 86400 / 2
    g = g.copy()
    tess = g[g.instrument == "TESS"].sort_values("t_centre")
    if len(tess) > 1:
        vals = tess.delay_s.values.copy()
        new = vals.copy()
        for i in range(1, len(vals)):
            k = np.round((new[i - 1] - vals[i]) / h)
            new[i] = vals[i] + k * h
        g.loc[tess.index, "delay_s"] = new
        print(tic, "TESS", np.round(vals, 0).tolist(), "->", np.round(new, 0).tolist())
    # compare unwrapped TESS with nearest ASAS-SN within 400 d (for info)
    a = g[g.instrument == "ASASSN"]
    tess = g[g.instrument == "TESS"]
    diffs = []
    for _, r in tess.iterrows():
        near = a[np.abs(a.t_centre - r.t_centre) < 400]
        if len(near):
            diffs.append((r.t_centre, r.delay_s - near.delay_s.values, near.delay_err_s.values,
                          near.band.values))
    print("  near ASASSN differences:", [(round(a, 0), np.round(b, 0).tolist(), c.tolist()) for a, b, c, e in diffs])
    g["note"] = g["note"].astype(str)
    out.append(g)
res = pd.concat(out).sort_values(["tic", "t_centre"]).reset_index(drop=True)
res.to_csv("teams/deepseek/clock_nine_oc.csv", index=False)
print("saved", len(res))
