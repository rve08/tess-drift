"""Derive per-sector eclipse times, gaps and their slopes from planet_shift_raw.csv."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

import other_timing as pt

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"

PAPER_WDOT = {  # 1e-3 deg/cycle, Table 1 omega_dot_obs
    274182408: 1.9, 396170777: 1.3, 56023695: 27.3, 61656788: 1.79,
    252497283: 2.7, 196989952: 2.57, 343127696: 22.2, 64366964: 11.5,
    286310830: 1.12, 399127035: 8.8,
}


def prep(raw):
    d = raw.copy()
    d["phase"] = [
        pt.STARS[int(r.tic)]["c"][r.type] + r.delta
        for r in d.itertuples()
    ]
    sig = np.where(np.isfinite(d.err_lin), d.err_lin, d.err)
    # the curvature error can be ~3x the linear one; be conservative where both exist
    both = np.isfinite(d.err) & np.isfinite(d.err_lin)
    sig2 = np.where(both, np.maximum(d.err.to_numpy(), d.err_lin.to_numpy()), sig)
    d["sig"] = sig2
    d["valid"] = (d.amp > 0.3) & np.isfinite(d.sig)
    return d


def weighted_line(x, y, s):
    w = 1.0 / s ** 2
    X = np.c_[np.ones_like(x), x]
    A = X * w[:, None]
    cov = np.linalg.inv(X.T @ A)
    q = cov @ (A.T @ y)
    r = y - X @ q
    chi2 = np.sum((r / s) ** 2)
    return q, cov, r, chi2


def leave_one_out(x, y, s):
    out = []
    for i in range(len(x)):
        m = np.arange(len(x)) != i
        if m.sum() >= 2:
            q, *_ = weighted_line(x[m], y[m], s[m])
            out.append(q[1])
    return np.array(out)


def analyze_kind(g, tic):
    """g: rows for one tic and one dataset (valid rows only). Return dict or None."""
    P = pt.STARS[tic]["P"]
    rp = g[g.type == "p"].set_index("sector")
    rs = g[g.type == "s"].set_index("sector")
    common = sorted(set(rp.index) & set(rs.index))
    if len(common) < 2:
        return None
    recs = []
    for sec in common:
        a, b = rp.loc[sec], rs.loc[sec]
        ph_p = a["phase"]
        ph_s = b["phase"]
        dg = ((ph_s - ph_p + 0.5) % 1.0) - 0.5  # cycles from P/2
        sig_dg = np.hypot(a["sig"], b["sig"])
        tmid = 0.5 * (a["tmid"] + b["tmid"])
        # times of the eclipse centres nearest the sector middle
        kp = int(round(tmid / P - ph_p))
        ks = int(round(tmid / P - ph_s))
        tp = (kp + ph_p) * P
        ts = (ks + ph_s) * P
        recs.append(dict(tic=tic, sector=sec, phase_p=ph_p, phase_s=ph_s, dg=dg,
                         gap_dev_sec=dg * P * 86400, sig_gap_sec=sig_dg * P * 86400,
                         sig_dg=sig_dg, tmid=tmid, t_p=tp, t_s=ts,
                         prov_p=a["prov"], prov_s=b["prov"], n_p=a["n_eclipses"],
                         n_s=b["n_eclipses"], sigp=a["sig"], sigs=b["sig"],
                         amp_p=a["amp"], amp_s=b["amp"]))
    rec = pd.DataFrame(recs)
    x = rec.tmid.to_numpy(float)
    y = rec.gap_dev_sec.to_numpy(float)
    s = rec.sig_gap_sec.to_numpy(float)
    q, cov, r, chi2 = weighted_line(x, y, s)
    dof = len(x) - 2
    scale = np.sqrt(max(1.0, chi2 / dof)) if dof > 0 else np.nan
    out = dict(tic=tic, n_sectors=len(x), slope_s_per_yr=q[1] * 365.25,
               slope_err_formal_s_per_yr=np.sqrt(cov[1, 1]) * 365.25,
               slope_err_scaled_s_per_yr=np.sqrt(cov[1, 1]) * 365.25 * scale,
               chi2=chi2, dof=dof, scale=scale,
               gap_mean_sec=float(np.mean(y)),
               gap_change_sec=float(y.max() - y.min()),
               span_yr=(x.max() - x.min()) / 365.25)
    # unweighted
    xu = x - x.mean()
    A = np.c_[np.ones_like(xu), xu]
    qu, *_ = np.linalg.lstsq(A, y, rcond=None)
    out["slope_unweighted_s_per_yr"] = qu[1] * 365.25
    out["loo_min_s_per_yr"] = leave_one_out(x, y, s).min() * 365.25 if len(x) > 2 else np.nan
    out["loo_max_s_per_yr"] = leave_one_out(x, y, s).max() * 365.25 if len(x) > 2 else np.nan
    # P-related: change in d(e cos omega)/dt from the gap slope
    # d(e cos omega)/dt = -(pi/(2P)) d(gap)/dt ; gap slope [s/day] -> days/day /86400
    dg_dt_day = q[1] / 86400.0  # days/day (gap deviation)
    de_cos_dt = -(np.pi / (2 * P)) * dg_dt_day  # per day
    out["d_ecosw_dt_per_yr"] = de_cos_dt * 365.25
    out["d_ecosw_dt_err_per_yr"] = (np.pi / (2 * P)) * (np.sqrt(cov[1, 1]) / 86400.0) * 365.25
    return out, rec


def main():
    raw = pd.read_csv(OUT / "planet_shift_raw.csv")
    d = prep(raw)
    d.to_csv(OUT / "planet_shift_valid.csv", index=False)

    summary = []
    gaprows = []
    for tic in pt.STARS:
        for kind in sorted(d.kind.unique()):
            g = d[(d.tic == tic) & (d.kind == kind) & d.valid]
            res = analyze_kind(g, tic)
            if res is None:
                continue
            out, rec = res
            out["kind"] = kind
            summary.append(out)
            gaprows.append(rec.assign(kind=kind, tic=tic))
    sm = pd.DataFrame(summary)
    gaps = pd.concat(gaprows, ignore_index=True)
    sm.to_csv(OUT / "planet_gap_summary.csv", index=False)
    gaps.to_csv(OUT / "planet_gaps.csv", index=False)
    pd.set_option("display.width", 300)
    print(sm[["tic", "kind", "n_sectors", "slope_s_per_yr", "slope_err_formal_s_per_yr",
              "slope_err_scaled_s_per_yr", "chi2", "scale", "gap_change_sec", "span_yr"]]
          .round(3).to_string(index=False))
    print("\nPer sector gaps for main kinds:")
    for (tic, kind), gg in gaps.groupby(["tic", "kind"]):
        if kind in ("clean", "qlp_raw", "qlp_rep"):
            print(tic, kind, " s".join(
                []))
            print("   " + " | ".join(f"s{int(r.sector)}:{r.gap_dev_sec:+.1f}+-{r.sig_gap_sec:.1f}"
                                      for r in gg.sort_values("sector").itertuples()))


if __name__ == "__main__":
    main()
