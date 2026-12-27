import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
raw = json.load(open(TEAM / "tip_screen_raw.json"))
rows = []
for star in raw:
    for ci, cand in enumerate(star["candidates"]):
        f = pd.DataFrame(cand["fits"])
        if len(f) < 3:
            continue
        t = f.tmid.to_numpy() / 365.25
        x = t - t.mean()
        out = dict(tic=star["tic"], P=star["P"], lap=star["lap"], e=star["e"], G=star["G"],
                   Tproxy=star["Tproxy"], idx=star["index"], prov=star["prov"],
                   cand=ci, c=cand["c"], W=cand["W"], depth0=cand["depth0"],
                   hw0=cand["hw0"], n=len(f), nsec=star["secs"])
        for name, val, err in [("D", f.depth.to_numpy(), f.depth_err.to_numpy()),
                               ("W", np.log(f.width.to_numpy()), f.logw_err.to_numpy())]:
            w = 1 / np.maximum(err, 1e-9)
            X = np.c_[np.ones(len(x)), x]
            q = np.linalg.lstsq(X * w[:, None], val * w, rcond=None)[0]
            resid = (val - X @ q) * w
            dof = max(1, len(x) - 2)
            chi2 = np.sum(resid ** 2)
            # scale error bars by sqrt(reduced chi2) if >1 (conservative)
            scale = max(1.0, (chi2 / dof) ** 0.5)
            cov = np.linalg.inv((X * w[:, None]).T @ (X * w[:, None])) * scale ** 2
            slope = q[1]
            se = np.sqrt(cov[1, 1])
            out[name + "_mean"] = q[0]
            out[name + "_slope"] = slope
            out[name + "_se"] = se
            out[name + "_sig"] = slope / se if se > 0 else 0
            out[name + "_chi2"] = chi2
            out[name + "_dof"] = dof
            out[name + "_scale"] = scale
        # relative depth slope if mean positive
        out["D_rel_slope_pct_yr"] = 100 * out["D_slope"] / out["D_mean"] if out["D_mean"] > 0 else np.nan
        rows.append(out)

df = pd.DataFrame(rows)
df["same_sign"] = (df.D_slope * df.W_slope) > 0
df["min_sig"] = df[["D_sig", "W_sig"]].min(axis=1)
df["both_sig"] = df.min_sig.where(df.same_sign, -np.abs(df.min_sig))
df.to_csv(TEAM / "tip_screen_analysis.csv", index=False)
print("stars raw", len(raw), "stars with candidates", len({r['tic'] for r in raw if r['candidates']}))
print("candidate eclipses", len(df), "same sign", df.same_sign.sum())
cols = ["tic", "idx", "G", "P", "lap", "e", "Tproxy", "prov", "nsec", "cand",
        "n", "D_mean", "D_rel_slope_pct_yr", "D_sig", "W_sig", "both_sig", "D_slope", "W_slope"]
print("\nTOP by min(sigD,sigW), same sign")
print(df[df.same_sign].sort_values("both_sig", ascending=False)[cols].head(25).to_string(index=False))
print("\nTOP by |W_sig| with depth same sign")
print(df[df.same_sign].sort_values("W_sig", key=lambda s: s.abs(), ascending=False)[cols].head(15).to_string(index=False))
print("\nstars no candidate/two candidates")
print("no candidates:", sorted(set(r["tic"] for r in raw if not r["candidates"]))[:30])
print("two candidates:", [(r["tic"], len(r["candidates"])) for r in raw if len(r["candidates"]) > 1])
