import json
import pathlib
import sys

import numpy as np
import pandas as pd

import tip_data as td
import tip_screen as ts

TEAM = pathlib.Path(__file__).resolve().parent
RAW = {r["tic"]: r for r in json.load(open(TEAM / "tip_screen_raw.json"))}
SEL = {str(r["tic"]): r for r in json.load(open(TEAM / "cache" / "tip" / "selection.json"))}


def do(tic, band="g"):
    star = RAW.get(str(tic))
    if star is None:
        return
    row = SEL[str(tic)]
    P, T0 = star["P"], star["T0"]
    z = td.load(str(tic))
    T = np.concatenate([q["t"] for q in z])
    Y = np.concatenate([q["y"] for q in z])
    f = TEAM / "cache" / "tip" / f"asassn_{tic}.csv"
    if not f.exists():
        return
    d = pd.read_csv(f, comment="#", low_memory=False)
    d = d[(d.band == band) & (d.detected == 1) & d.mag.notna() & d.mag_err.notna()].copy()
    d = d[d.mag_err < 0.05]
    d["t"] = d.bjd - 2457000.0
    d["y"] = 10 ** (-0.4 * (d.mag - np.median(d.mag)))
    d["yr"] = np.floor(d.t / 365.25).astype(int)
    print("\n=== TIC", tic, "band", band, "N", len(d), "years",
          d.yr.min(), d.yr.max(), "P", P)
    for ci, cand in enumerate(star["candidates"]):
        c, W = cand["c"], cand["W"]
        tpl = ts.make_template(T, Y, P, T0, c, W)
        if tpl is None:
            print(" cand", ci, "no tpl")
            continue
        grid, tv, depth0, base0, hw0 = tpl
        print(" cand", ci, "c %.3f W %.3f depth0 %.4f" % (c, W, depth0))
        rows = []
        for yr, q in d.groupby("yr"):
            if len(q) < 80:
                continue
            r = ts.fit_sector(q.t.to_numpy(), q.y.to_numpy(), P, T0, c, W,
                              grid, tv, depth0, base0, hw0)
            if r:
                r.update(year=int(yr), tmid=float(q.t.mean()), n=len(q))
                rows.append(r)
        if not rows:
            continue
        for r in rows:
            print("  yr", r["year"], "t", round(r["tmid"], 0), "D %.4f+-%.4f" %
                  (r["depth"], r["depth_err"]), "W %.3f+-%.3f" %
                  (r["width"], r["logw_err"] * r["width"]), "n", r["n"])
        # linear slopes
        if len(rows) >= 3:
            fdf = pd.DataFrame(rows)
            t = fdf.tmid.to_numpy() / 365.25
            for nm, val, err in [("D", fdf.depth.to_numpy(), fdf.depth_err.to_numpy()),
                                 ("W", np.log(fdf.width.to_numpy()),
                                  fdf.logw_err.to_numpy())]:
                w = 1 / np.maximum(err, 1e-9)
                X = np.c_[np.ones(len(t)), t - t.mean()]
                q = np.linalg.lstsq(X * w[:, None], val * w, rcond=None)[0]
                rr = (val - X @ q) * w
                dof = max(1, len(t) - 2)
                sc = max(1.0, np.sqrt(np.sum(rr ** 2) / dof))
                C = np.linalg.inv((X * w[:, None]).T @ (X * w[:, None])) * sc ** 2
                print("   ", nm, "slope/yr %.5f +- %.5f (%.1f sigma)" %
                      (q[1], np.sqrt(C[1, 1]), q[1] / np.sqrt(C[1, 1])))


if __name__ == "__main__":
    for tic in ["201634173", "239649334", "288623219", "185615681", "356787834", "265274458"]:
        do(tic, "g")
