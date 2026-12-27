"""76-ds-a: freeze the blind verdict table (before opening Claude's verdict file)."""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "repeat_gaia"
PAPER = TEAM.parent / "claude" / "paper_gaia_periods"
Z = 1.959963984540054


def wilson(k, n):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return (100 * (c - h), 100 * (c + h))


def main():
    res = {}
    for line in (OUT / "stage_results.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            res[int(r["source_id"])] = r
    s = pd.read_csv(OUT / "sample_with_tics.csv")
    print("results", len(res), "sample", len(s))
    missing = set(s.source_id.astype("int64")) - set(res)
    print("missing results", len(missing))
    rows, trows = [], []
    for r in s.itertuples(index=False):
        sid = int(r.source_id)
        x = res.get(sid)
        if x is None:
            rows.append({"source_id": sid, "group": r.group, "tic": getattr(r, "tic", np.nan),
                         "N": r.N, "E": r.E, "eccentricity": r.eccentricity,
                         "gaia_only_call": r.gaia_only_call, "gaia_depth": r.derived_primary_ecl_depth,
                         "verdict": "missing", "reason": "not analyzed", "has_lc": False})
            continue
        f = x.get("family", {})
        row = {"source_id": sid, "group": x["group"], "tic": x["tic"], "N": x["N"], "E": x["E"],
               "eccentricity": x["eccentricity"], "g_median": x["g_median"],
               "gaia_only_call": x["gaia_only_call"], "gaia_depth": x["gaia_depth"],
               "has_lc": x["has_lc"], "npts": x["npts"], "nsec": x["nsec"], "span": x["span"],
               "sigma": x["sigma"], "verdict": x["verdict"], "reason": x["reason"],
               "ratio_EN": x["E"] / x["N"]}
        for fam in ("N", "E"):
            ff = f.get(fam, {})
            row[f"{fam}_present"] = ff.get("present", False)
            row[f"{fam}_score"] = ff.get("score", 0.0)
            row[f"{fam}_best_z"] = ff.get("best_z", 0.0)
            row[f"{fam}_zexp"] = ff.get("zexp", 0.0)
            row[f"{fam}_best_trial"] = ff.get("best_trial", "")
        rows.append(row)
        for tr in x.get("trials", []):
            trows.append({"source_id": sid, "group": x["group"], "family": tr["family"],
                          "mult": tr["mult"], "P0": tr["P0"], "P_best": tr["P_best"],
                          "R": tr["R"], "n_off": tr["n_off"], "off": tr["off"],
                          "nbins": tr["nbins"], "z": tr["z"], "z_exact": tr["z_exact"],
                          "depth": tr["depth"], "phase": tr["phase"], "width_bins": tr["width"],
                          "nwin": tr["nwin"], "ncyc": tr["ncyc"], "nsec": tr["nsec"],
                          "present": tr["present"]})
    v = pd.DataFrame(rows).sort_values(["group", "source_id"]).reset_index(drop=True)
    t = pd.DataFrame(trows)
    v.to_csv(TEAM / "repeat_gaia_verdicts.csv", index=False)
    t.to_csv(TEAM / "repeat_gaia_trials.csv", index=False)
    print(v.groupby(["group", "verdict"]).size().to_string())
    print(v.groupby(["group", "reason"]).size().to_string())

    # Gaia-only rule on my blind verdicts
    summ = []
    for label, sub in (("S1_Nlt13", v[v.group == "S1"]), ("S1+S2", v)):
        dec = sub[sub.verdict.isin(["orbit", "eclipse"])]
        for call in ("orbit", "eclipse"):
            cc = dec[dec.gaia_only_call == call]
            k = int((cc.verdict == call).sum())
            lo, hi = wilson(k, len(cc))
            summ.append({"sample": label, "call": call, "n_decided": len(cc), "correct": k,
                         "pct": 100 * k / len(cc) if len(cc) else np.nan, "ci_lo": lo, "ci_hi": hi})
            print(label, call, f"{k}/{len(cc)}", f"{100*k/max(len(cc),1):.1f}%", f"[{lo:.1f},{hi:.1f}]")
        cc = dec[dec.gaia_only_call.isin(["orbit", "eclipse"])]
        k = int(((cc.verdict == cc.gaia_only_call)).sum())
        lo, hi = wilson(k, len(cc))
        summ.append({"sample": label, "call": "both", "n_decided": len(cc), "correct": k,
                     "pct": 100 * k / len(cc) if len(cc) else np.nan, "ci_lo": lo, "ci_hi": hi})
        print(label, "both", f"{k}/{len(cc)}", f"{100*k/max(len(cc),1):.1f}%", f"[{lo:.1f},{hi:.1f}]")
    pd.DataFrame(summ).to_csv(TEAM / "repeat_gaia_rule_test.csv", index=False)

    # E = 1.5 N excess in the 741
    d = pd.read_csv(PAPER / "gaia_short_orbits_741.csv")
    r = d.eclipse_period_d / d.orbit_period_d
    near15 = ((r / 1.5 - 1).abs() < 0.002)
    print("741: near 1.5N:", int(near15.sum()))
    # ten non-overlapping windows of the same relative width in [1.40,1.60], excluding 1.5
    w = 0.004 * 1.5
    edges = np.linspace(1.40, 1.60, 11)
    cnts = []
    for a, b in zip(edges[:-1], edges[1:]):
        mid = 0.5 * (a + b)
        if abs(mid - 1.5) < 1e-9:
            cnts.append(np.nan)
            continue
        cnts.append(int(((r >= a) & (r < b)).sum()))
    print("window counts", cnts, "mean excl 1.5:", np.nanmean(cnts))
    ex = pd.DataFrame({"window": range(10), "a": edges[:-1], "b": edges[1:], "n": cnts})
    ex.to_csv(TEAM / "repeat_gaia_ratio_windows.csv", index=False)
    print("my sample near 1.5N verdicts:")
    print(v[v.ratio_EN.sub(1.5).abs() / 1.5 < 0.002][
        ["source_id", "group", "N", "E", "ratio_EN", "verdict", "reason", "gaia_only_call"]].to_string())


if __name__ == "__main__":
    main()
