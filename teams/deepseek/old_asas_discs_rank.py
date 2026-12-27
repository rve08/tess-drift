"""Rank the Gaia DR4 sample and select the top 1,500 (+ forced controls)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from old_asas_discs_lib import (BTJD_J2016, conj_epoch_sigma,
                                conj_uncertainty)

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
RAW = CACHE / "sample_raw.csv"
CTRL = CACHE / "controls_raw.csv"
OUT = CACHE / "sample_selected.csv"
SUM = CACHE / "sample_selection_summary.json"
NTOP = 1500
CONTROLS = {
    5593826360487373696: "TIC 150085705",
    5404908173836312448: "TIC 135917659",
    427087807010098048: "V339 Cas",
}
NUMCOLS = ["period", "period_error", "t_periastron", "t_periastron_error",
           "eccentricity", "eccentricity_error", "inclination",
           "inclination_error", "arg_periastron", "arg_periastron_error",
           "significance", "gof", "bic", "phot_g_mean_mag", "gs_dec",
           "parallax", "parallax_error", "bp_rp", "ruwe", "mass_function"]


def prep(df):
    for c in NUMCOLS:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df["source_id"] = df["source_id"].astype("int64")
    df["period_rel_err"] = df.period_error / df.period.abs()
    df = df.sort_values(["source_id", "significance", "period_rel_err"],
                        ascending=[True, False, True], na_position="last")
    return df.drop_duplicates("source_id", keep="first").copy()


def add_ephem(u):
    n = len(u)
    e = u.eccentricity.to_numpy(float)
    P = u.period.to_numpy(float)
    tp = u.t_periastron.to_numpy(float)
    w = u.arg_periastron.to_numpy(float)
    Pe = u.period_error.to_numpy(float)
    tpe = u.t_periastron_error.to_numpy(float)
    ee = u.eccentricity_error.to_numpy(float)
    we = u.arg_periastron_error.to_numpy(float)
    valid = (np.isfinite(P) & np.isfinite(tp) & np.isfinite(e) & np.isfinite(w) &
             np.isfinite(Pe) & np.isfinite(tpe) & np.isfinite(ee) & np.isfinite(we) &
             (P > 0) & (e >= 0) & (e < 0.99) & (Pe > 0) & (tpe >= 0) &
             (ee >= 0) & (we >= 0))
    tcref = np.full((n, 2), np.nan)
    sig = np.full((n, 2), np.nan)
    tc16 = np.full((n, 2), np.nan)
    sig0 = np.full((n, 2), np.nan)
    if valid.any():
        tr, sg, tc = conj_uncertainty(P[valid], tp[valid], e[valid], w[valid],
                                      Pe[valid], tpe[valid], ee[valid], we[valid])
        tcref[valid] = tr.T
        sig[valid] = sg.T
        tc16[valid] = tc.T
        se = conj_epoch_sigma(P[valid], tp[valid], e[valid], w[valid],
                              tpe[valid], ee[valid], we[valid])
        sig0[valid] = se.T
    u = u.copy()
    u["sigma_epoch_1"] = sig0[:, 0]
    u["sigma_epoch_2"] = sig0[:, 1]
    u["t_conj_ref_1"] = tcref[:, 0] + BTJD_J2016
    u["t_conj_ref_2"] = tcref[:, 1] + BTJD_J2016
    u["sigma_ref_1"] = sig[:, 0]
    u["sigma_ref_2"] = sig[:, 1]
    u["t_conj_J2016_1"] = tc16[:, 0] + BTJD_J2016
    u["t_conj_J2016_2"] = tc16[:, 1] + BTJD_J2016
    with np.errstate(all="ignore"):
        u["sigma_ref_min"] = np.nanmin(sig, axis=1)
    u["ephem_valid"] = valid
    u["rank_order"] = np.nan
    u["selection_rank"] = -1
    u["in_top1500"] = False
    u["forced_control"] = False
    return u


def main():
    df = pd.read_csv(RAW, low_memory=False)
    n_raw = len(df)
    uniq = add_ephem(prep(df))
    n_uniq = len(uniq)
    print("raw rows", n_raw, "unique", n_uniq, flush=True)

    order = uniq.sort_values(["ephem_valid", "sigma_ref_min", "significance", "source_id"],
                             ascending=[False, True, False, True],
                             na_position="last").index
    uniq.loc[order, "rank_order"] = np.arange(1, n_uniq + 1)
    top = order[:NTOP]
    uniq.loc[top, "selection_rank"] = np.arange(1, len(top) + 1)
    uniq.loc[top, "in_top1500"] = True
    sample_valid = int(uniq.ephem_valid.sum())

    # forced controls which did NOT pass the sample cuts (read their own rows)
    forced = []
    extra_rows = []
    if CTRL.exists():
        ce = add_ephem(prep(pd.read_csv(CTRL, low_memory=False)))
        for sid, name in CONTROLS.items():
            if sid in set(uniq.source_id):
                continue
            hit = ce.index[ce.source_id == sid]
            if len(hit) == 0:
                forced.append({"source_id": str(sid), "name": name,
                               "status": "not_in_controls_fetch"})
                print("control", name, sid, "not in controls fetch", flush=True)
                continue
            r = ce.loc[hit[0]].copy()
            r["forced_control"] = True
            r["in_top1500"] = False
            r["selection_rank"] = -1
            r["rank_order"] = np.nan
            extra_rows.append(r)
            print("control", name, sid, "forced in from controls_raw; G=%.3f dec=%.2f "
                  "period=%.2f incl=%.2f sigma_ref_min=%.2f" %
                  (r.phot_g_mean_mag, r.gs_dec, r.period, r.inclination,
                   r.sigma_ref_min), flush=True)
    if extra_rows:
        uniq = pd.concat([uniq, pd.DataFrame(extra_rows)], ignore_index=True)

    for sid, name in CONTROLS.items():
        hit = uniq.index[uniq.source_id == sid]
        if len(hit) == 0:
            if not any(f.get("source_id") == str(sid) for f in forced):
                forced.append({"source_id": str(sid), "name": name,
                               "status": "not_in_raw_sample"})
                print("control", name, sid, "NOT in raw sample", flush=True)
            continue
        i = hit[0]
        if not uniq.at[i, "in_top1500"]:
            uniq.at[i, "forced_control"] = True
        entry = {"source_id": str(sid), "name": name,
                 "status": "already_in_top1500" if uniq.at[i, "in_top1500"] else "forced_in",
                 "selection_rank": int(uniq.at[i, "rank_order"])
                 if np.isfinite(uniq.at[i, "rank_order"]) else None,
                 "G": float(uniq.at[i, "phot_g_mean_mag"]),
                 "dec": float(uniq.at[i, "gs_dec"]),
                 "period": float(uniq.at[i, "period"]),
                 "inclination": float(uniq.at[i, "inclination"]),
                 "ephem_valid": bool(uniq.at[i, "ephem_valid"]),
                 "sigma_ref_min": (None if not np.isfinite(uniq.at[i, "sigma_ref_min"])
                                   else float(uniq.at[i, "sigma_ref_min"]))}
        forced = [x for x in forced if not (x.get("name") == name and
                                            x.get("status") not in ("already_in_top1500", "forced_in"))]
        forced.append(entry)
        print("control", entry, flush=True)

    sel = uniq[uniq.in_top1500 | uniq.forced_control].copy()
    sel = sel.sort_values(["in_top1500", "selection_rank", "source_id"],
                          ascending=[False, True, True])
    sel.to_csv(OUT, index=False)
    summ = {
        "raw_rows": int(n_raw),
        "unique_sources": int(n_uniq),
        "ephem_valid": sample_valid,
        "top_n_requested": NTOP,
        "selected_rows": int(len(sel)),
        "selected_ranked": int((sel.selection_rank > 0).sum()),
        "selected_forced_controls": int(sel.forced_control.sum()),
        "selection_rank_max": int(sel.selection_rank.max()),
        "sigma_ref_min_quantiles": [None if not np.isfinite(uniq.sigma_ref_min).any()
                                      else float(x) for x in
                                      np.nanquantile(uniq.sigma_ref_min,
                                                     [0, .1, .25, .5, .75, .9, .99, 1])],
        "selected_sigma_ref_min_quantiles": [float(x) for x in
            np.nanquantile(sel.sigma_ref_min, [0, .25, .5, .75, .99, 1])],
        "selected_solution_types": {str(k): int(v) for k, v in
                                    sel.solution_type.value_counts().items()},
        "selected_inclination_range": [float(sel.inclination.min()), float(sel.inclination.max())],
        "selected_G_range": [float(sel.phot_g_mean_mag.min()), float(sel.phot_g_mean_mag.max())],
        "selected_dec_range": [float(sel.gs_dec.min()), float(sel.gs_dec.max())],
        "selected_period_range": [float(sel.period.min()), float(sel.period.max())],
        "controls": forced,
    }
    SUM.write_text(json.dumps(summ, indent=2), encoding="utf-8")
    print(json.dumps(summ, indent=2), flush=True)
    print("wrote", OUT, OUT.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
