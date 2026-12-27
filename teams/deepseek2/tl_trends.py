"""Per-aperture eclipse depth / width trends for the three-leads job.

Uses the TESScut cutout fits (tl_cutout_fits.csv), the TARS reduction check
(tl_tars_19492883.csv) and the earlier QLP fits.  Partial sector 99 and the
secondary eclipse of sector 9 of 19492883 (not covered; width at bound) are
excluded.  A weighted linear slope is fitted against the sector mean BTJD.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "three_leads"

# valid sectors per star and eclipse: 19492883 S9 secondary was not covered
PRIM = {66033395: [7, 34, 88], 19492883: [8, 9, 35, 62, 89], 356318101: [25, 26, 52, 53, 79]}
SEC = {66033395: [7, 34, 88], 19492883: [8, 35, 62, 89], 356318101: [25, 26, 52, 53, 79]}
PARAM = {"primary": [("d_p", "e_d_p"), ("fwhm_p_h", "e_fwhm_p_h")],
         "secondary": [("d_s", "e_d_s"), ("fwhm_s_h", "e_fwhm_s_h")]}


def wfit(t, y, e):
    w = 1.0 / e ** 2
    X = np.vstack([np.ones_like(t), t]).T
    A = X.T @ (X * w[:, None])
    c = np.linalg.solve(A, X.T @ (w * y))
    se = np.sqrt(np.diag(np.linalg.inv(A)))
    chi2 = float((((y - X @ c) / e) ** 2).sum())
    span = float(t.max() - t.min())
    rel = c[1] * span / np.mean(y)
    erel = se[1] * span / np.mean(y)
    return c[1], se[1], rel, erel, chi2, len(t) - 2, span


def trends(d, tic, dataset, aperture):
    rows = []
    for label, secs in [("primary", PRIM[tic]), ("secondary", SEC[tic])]:
        s = d[(d.sector.isin(secs))]
        for y, ey in PARAM[label]:
            if len(s) < 2:
                continue
            sl, se, rel, erel, chi2, dof, span = wfit(
                s.tmean.values, s[y].values, s[ey].values)
            rows.append(dict(tic=tic, dataset=dataset, aperture=aperture, eclipse=label,
                             param=y, n=len(s), span_d=span, slope_per_day=sl,
                             slope_err=se, rel_change_pct=100 * rel,
                             rel_change_err_pct=100 * erel,
                             chi2=chi2, dof=dof,
                             chi2_red=chi2 / dof if dof else np.nan,
                             values=";".join(f"{v:.5f}" for v in s[y].values)))
    return rows


def main():
    cut = pd.read_csv(ROOT / "tl_cutout_fits.csv")
    rows = []
    for tic in (66033395, 19492883, 356318101):
        for r in (1.5, 2.5, 4.0):
            d = cut[(cut.tic == tic) & (cut.radius == r)]
            rows += trends(d, tic, "TESScut cutout", f"r={r} px")
    tars = pd.read_csv(ROOT / "tl_tars_19492883.csv")
    rows += trends(tars, 19492883, "TARS", "lc")
    qlp = pd.read_csv(TEAM / "cache" / "changing_leads" / "tess_19492883_trueP_fits.csv")
    qlp = qlp[qlp["mode"] == "free"]
    rows += trends(qlp, 19492883, "QLP SAP", "lc")
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "tl_trends.csv", index=False)
    pd.set_option("display.width", 250)
    print(out[out.tic == 19492883][
        ["dataset", "aperture", "eclipse", "param", "n", "rel_change_pct",
         "rel_change_err_pct", "chi2_red", "values"]].to_string(index=False))
    print()
    for tic in (66033395, 356318101):
        print("=====", tic)
        print(out[(out.tic == tic) & (out.aperture.isin(["r=1.5 px", "r=2.5 px"]))][
            ["aperture", "eclipse", "param", "n", "rel_change_pct",
             "rel_change_err_pct", "chi2_red", "values"]].to_string(index=False))


if __name__ == "__main__":
    main()
