"""57-ds3-a: apply frozen D1-D3 trend thresholds to the fitted depths / FWHMs."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
r = pd.read_csv(D / "fit_results.csv")
BASE = 2200.0


def wlin(x, y, e):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    e = np.asarray(e, float)
    w = 1.0 / e ** 2
    X = np.vstack([np.ones_like(x), x - x.mean()]).T
    A = X.T @ (w[:, None] * X)
    cov = np.linalg.inv(A)
    beta = cov @ (X.T @ (w * y))
    pred = X @ beta
    chi2 = np.sum(((y - pred) / e) ** 2)
    dof = len(x) - 2
    # scale line covariance by chi2/dof if > 1 (conservative; like deepseek2)
    scale = max(1.0, chi2 / dof) if dof > 0 else 1.0
    slope, s_slope = beta[1], np.sqrt(cov[1, 1])
    return dict(slope=slope, e_slope=s_slope, mean=float(np.mean(y)),
                rel=slope * BASE / np.mean(y) * 100,
                e_rel=s_slope * BASE / np.mean(y) * 100,
                rel_unscaled=slope * BASE / np.mean(y) * 100,
                sig=slope / s_slope, chi2=chi2, dof=dof, chi2red=chi2 / dof if dof > 0 else np.nan)


rows = []
for dataset in ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]:
    d = r[r.dataset == dataset].sort_values("sector")
    variants = [("all", d)]
    if dataset.startswith("cut"):
        variants.append(("S7_34_88_only", d[d.sector.isin([7, 34, 88])]))
    for vname, dd in variants:
        for qty, col, ecol in [("depth_p", "depth_p", "e_depth_p"), ("depth_s", "depth_s", "e_depth_s"),
                               ("fwhm_p", "fwhm_p_h", "e_fwhm_p_h"), ("fwhm_s", "fwhm_s_h", "e_fwhm_s_h")]:
            o = wlin(dd.tmid, dd[col], dd[ecol])
            rows.append(dict(dataset=dataset, variant=vname, qty=qty, nsec=len(dd),
                             sectors=",".join(str(int(s)) for s in dd.sector),
                             t_first=dd.tmid.min(), t_last=dd.tmid.max(),
                             first=float(dd[col].iloc[0]), last=float(dd[col].iloc[-1]),
                             **o))
tr = pd.DataFrame(rows)
tr.to_csv(D / "oe_trends.csv", index=False)
pd.set_option("display.width", 250)
print(tr[["dataset", "variant", "qty", "nsec", "first", "last", "rel", "sig", "chi2red"]].to_string(index=False, float_format=lambda x: f"{x:9.2f}"))
print()
# frozen thresholds
for label, qty, rule in [
        ("D1 secondary deepens", "depth_s", ("positive sign in >=3/4 reductions, rel>+20%, sig>3 in >=2")),
        ("D2 primary fades", "depth_p", ("negative sign in >=3/4, rel<-3%, sig>3 in >=2")),
        ("D3 FWHM unchanged", "fwhm_s", ("|rel|<15% in >=3/4"))]:
    print("==", label, rule)
    for dataset in ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]:
        row = tr[(tr.dataset == dataset) & (tr.variant == "all") & (tr.qty == qty)].iloc[0]
        print(f"  {dataset:9s} rel={row.rel:+.1f}% +- {row.e_rel:.1f} sig={row.sig:+.1f} first={row['first']:.4f} last={row['last']:.4f}")
print("== D3 primary FWHM")
for dataset in ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]:
    row = tr[(tr.dataset == dataset) & (tr.variant == "all") & (tr.qty == "fwhm_p")].iloc[0]
    print(f"  {dataset:9s} rel={row.rel:+.1f}% +- {row.e_rel:.1f} sig={row.sig:+.1f}")
