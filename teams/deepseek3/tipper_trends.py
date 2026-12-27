"""51-ds3-b: trends of per-sector eclipse FWHM and depth (same telescope only)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "kill_four_tippers"
w = pd.read_csv(TEAM / "tipper_width_sectors.csv")
w["good"] = (w.get("error", "").isna() if "error" in w else True)
for c in ["fit_rms_p", "fit_rms_s", "depth_p", "depth_s", "fwhm_p_h", "fwhm_s_h",
          "fwhm_p_err_h", "fwhm_s_err_h"]:
    w[c] = pd.to_numeric(w[c], errors="coerce") if c in w else np.nan
w["good"] = w.good & (w.fit_rms_p < 0.05) & (w.fit_rms_s < 0.05) & \
            (w.depth_p > 0.01) & (w.depth_p < 0.9) & (w.depth_s > 0.005) & (w.depth_s < 0.9) & \
            w.fwhm_p_h.notna() & w.fwhm_s_h.notna()
w["year"] = (w.tmid - 2000.0) / 365.25
print("good sectors per star:")
print(w[w.good].groupby("tic")[["sector", "provenance", "exptime", "tmid"]].apply(lambda z: list(zip(z.sector, z.provenance, z.exptime))).to_string())


def trend(d, y, ye):
    """weighted linear fit; returns slope per year, formal sigma, chi2red-inflated sigma."""
    x = d.tmid.to_numpy(float)
    yy = d[y].to_numpy(float)
    ee = d[ye].to_numpy(float) if ye else None
    if ee is None or not np.all(np.isfinite(ee) & (ee > 0)):
        ee = np.full(len(x), np.nan)
    sigma = np.std(yy - np.polyval(np.polyfit(x, yy, 1), x)) if len(yy) > 2 else np.nan
    ee = np.where(np.isfinite(ee) & (ee > 0), ee, sigma)
    W = 1.0 / ee ** 2
    xc = x - np.mean(x)
    slope = np.sum(W * xc * (yy - np.sum(W * yy) / np.sum(W))) / np.sum(W * xc * xc)
    se = np.sqrt(1.0 / np.sum(W * xc * xc))
    pred = np.sum(W * yy) / np.sum(W) + slope * xc
    chi2 = np.sum(W * (yy - pred) ** 2)
    dof = len(x) - 2
    red = chi2 / dof if dof > 0 else np.nan
    se_infl = se * np.sqrt(max(1.0, red)) if np.isfinite(red) else se
    return dict(n=len(x), slope_per_day=float(slope), sigma_formal=float(se),
                chi2red=float(red), sigma_inflated=float(se_infl),
                z_formal=float(slope / se), z_inflated=float(slope / se_infl),
                span_d=float(x.max() - x.min()),
                change_over_span=float(slope * (x.max() - x.min())),
                pct_over_span=float(100 * slope * (x.max() - x.min()) / np.mean(yy)))


out = {}
for tic, d in w[w.good].groupby("tic"):
    out[tic] = {}
    print("\n===", tic)
    for label, d2 in [("all_good", d), ("no_1800s", d[d.exptime <= 600])]:
        out[tic][label] = {}
        for y, ye, kind in [("fwhm_p_h", "fwhm_p_err_h", "length"),
                            ("fwhm_s_h", "fwhm_s_err_h", "length"),
                            ("depth_p", None, "depth"), ("depth_s", None, "depth")]:
            dd = d2
            if kind == "depth":
                # same telescope/pipeline only; TESS-SPOC if there are >=3, else QLP pre-99
                sp = dd[dd.provenance == "TESS-SPOC"]
                ql = dd[(dd.provenance == "QLP") & (dd.sector < 99)]
                if len(sp) >= 3:
                    dd = sp
                elif len(ql) >= 3:
                    dd = ql
                else:
                    out[tic][label][y] = dict(n=0, note="not enough same-pipeline depth points")
                    continue
            if len(dd) < 3:
                out[tic][label][y] = dict(n=len(dd), note="fewer than 3 sectors")
                continue
            t = trend(dd, y, ye)
            # drop-one
            drops = []
            if len(dd) >= 4:
                for i in range(len(dd)):
                    q = trend(dd.drop(dd.index[i]), y, ye)
                    drops.append(dict(dropped=int(dd.sector.iloc[i]),
                                      slope=float(q["slope_per_day"]),
                                      z_formal=float(q["z_formal"]),
                                      z_infl=float(q["z_inflated"])))
            t["drop_one_min_abs_z_infl"] = float(min(abs(x["z_infl"]) for x in drops)) if drops else None
            t["drop_one_same_sign"] = bool(all(np.sign(x["slope"]) == np.sign(t["slope_per_day"]) for x in drops)) if drops else None
            t["drop_one"] = drops
            t["provenance"] = sorted(dd.provenance.unique().tolist())
            out[tic][label][y] = t
            print(f"{label:9s} {y:12s} n={t['n']} slice/day={t['slope_per_day']:.4g} "
                  f"z_formal={t['z_formal']:.2f} z_infl={t['z_inflated']:.2f} "
                  f"chi2red={t['chi2red']:.2f} change/span={t['change_over_span']:.4g} "
                  f"pct={t['pct_over_span']:.2f}% rip_min_z={t['drop_one_min_abs_z_infl']} same={t['drop_one_same_sign']} prov={t['provenance']}")
(TEAM / "tipper_trends.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
w.to_csv(TEAM / "tipper_width_sectors_goodflag.csv", index=False)
