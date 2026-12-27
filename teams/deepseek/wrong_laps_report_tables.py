"""65-ds-a: final tables for the report."""
from __future__ import annotations

import math
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, cen - half), min(1.0, cen + half)


def main():
    v = pd.read_csv(OUT / "verdicts_all.csv")
    v["false_lap"] = v.verdict.isin(["slow_only", "harmonic_both"])
    # main per-star sample table
    cols = ["group", "source_id", "tic", "P_eb", "P_slow", "q", "row_class", "solution_type",
            "verdict", "false_lap", "rf", "rs", "f_z", "f_depth", "f_ncyc", "s_z", "s_depth",
            "s_ncyc", "sigma", "npts", "nsec", "span", "derived_primary_ecl_depth",
            "derived_primary_ecl_depth_error", "derived_primary_ecl_duration",
            "derived_secondary_ecl_depth", "g_skewness", "g_signal_to_noise", "reduced_chi2",
            "classification_score", "global_ranking", "g_num_obs", "model_type",
            "sample_classification", "eccentricity", "inclination", "frequency_error",
            "frequency", "g_median", "zexp_f", "zexp_s"]
    cols = [c for c in cols if c in v.columns]
    v[cols].to_csv(TEAM / "wrong_laps_in_gaia.csv", index=False)

    # ---------- summary numbers ----------
    rows = []

    def add(section, metric, value, n=np.nan, frac=np.nan, lo=np.nan, hi=np.nan, note=""):
        rows.append(dict(section=section, metric=metric, value=value, n=n, fraction=frac,
                         ci_low=lo, ci_high=hi, note=note))

    eb = pd.read_parquet(OUT / "eb_all.parquet")
    add("sample", "EB sources G<14.5 (g_median)", int((eb.g_median < 14.5).sum()), note="vari_eclipsing_binary; G = g_median, validated against TIC G on 83 stars to <0.006 mag")
    add("sample", "EB G<14.5 with >=1 NSS row", 65130, note="the joined sample")
    add("sample", "NSS rows for these sources", 72589)
    add("sample", "sources with >1 NSS row", 6855 + 299 + 2)

    # read join classes for counts
    jr = pd.read_parquet(OUT / "join_rows_g145.parquet")
    slow = jr[jr.is_slowest].copy()
    for c in ["same", "simple_multiple", "other"]:
        k = int((slow.row_class == c).sum())
        lo, hi = wilson(k, len(slow))
        add("slow-row class", c, k, len(slow), k / len(slow), lo, hi)

    # tolerance robustness (slow-row)
    q = slow.q.values
    for tol in (0.003, 0.01, 0.02):
        same = np.abs(q - 1) <= tol
        mul = np.zeros(len(slow), bool)
        for k in range(2, 11):
            mul |= (np.abs(q / k - 1) <= tol) | (np.abs(q * k - 1) <= tol)
        cc = np.where(same, "same", np.where(mul, "simple_multiple", "other"))
        for c in ["same", "simple_multiple", "other"]:
            add(f"slow-row class tol={tol}", c, int((cc == c).sum()))

    # source-level precedence and row-level counts
    g = jr.groupby("source_id")
    sc = pd.Series("other", index=g.size().index)
    sc[g["is_mul"].any()] = "simple_multiple"
    sc[g["is_same"].any()] = "same"
    for c in ["same", "simple_multiple", "other"]:
        add("source precedence class", c, int((sc == c).sum()))
    for c in ["same", "simple_multiple", "other"]:
        add("all-row class", c, int((jr.row_class == c).sum()), len(jr))

    # TESS verdicts by sample
    for grp, n_total in (("A", 200), ("B", 100), ("S", 50)):
        x = v[v.group == grp]
        for verdict, k in x.verdict.value_counts().items():
            add(f"TESS verdict {grp}", verdict, int(k), n_total)
        k = int(x.false_lap.sum())
        lo, hi = wilson(k, n_total)
        add(f"TESS verdict {grp}", "FALSE (slow_only + harmonic_both)", k, n_total, k / n_total, lo, hi)
        classified = int((~x.verdict.isin(["no_light", "cannot_tell"])).sum())
        lo, hi = wilson(k, classified)
        add(f"TESS verdict {grp}", "false / classified (excl no_light, cannot_tell)", k, classified, k / classified, lo, hi)
        ct = int(x.verdict.isin(["cannot_tell", "neither_seen"]).sum())
        sens = int((~x.verdict.isin(["no_light"])).sum()) - int((x.verdict == "neither_seen").sum()) - int((x.verdict == "cannot_tell").sum())
        add(f"TESS verdict {grp}", "usable TESS light curve", int(x.verdict.ne("no_light").sum()), n_total)
        add(f"TESS verdict {grp}", "TIC matched", int(x.tic.notna().sum()), n_total)

    # strict + relaxed (slow ncyc>=2) false fractions in A and B
    for grp, n_total in (("A", 200), ("B", 100)):
        x = v[v.group == grp].copy()
        fast = (x.f_z >= 20) & (x.rf >= .2) & (x.f_ncyc >= 3)
        slow2 = (x.s_z >= 20) & (x.rs >= .2) & (x.s_ncyc >= 2)
        # harmonic if both and q small rational
        def sm(qq):
            if not np.isfinite(qq):
                return False
            for den in range(1, 13):
                num = round(qq * den)
                if num < 1 or num > 12:
                    continue
                if abs(qq - num / den) / (num / den) <= 0.005:
                    return True
            return False
        both = fast & slow2
        harm = both & x.q.map(sm)
        slow_only = slow2 & ~fast
        k = int((slow_only | harm).sum())
        lo, hi = wilson(k, n_total)
        add("TESS relaxed slow ncyc>=2", f"false {grp}", k, n_total, k / n_total, lo, hi,
            note="after validating on the one known slow eclipser in the TESS samples (TIC 431701993)")
        add("TESS relaxed slow ncyc>=2", f"slow_only {grp}", int(slow_only.sum()))
        add("TESS relaxed slow ncyc>=2", f"both real triple {grp}", int((both & ~harm).sum()))
        add("TESS relaxed slow ncyc>=2", f"harmonic_both {grp}", int(harm.sum()))

    # combined A+B (strict)
    ab = v[v.group.isin(["A", "B"])]
    k = int(ab.false_lap.sum())
    lo, hi = wilson(k, 300)
    add("A+B combined strict", "false", k, 300, k / 300, lo, hi)
    # combined relaxed
    x = ab.copy(); fast = (x.f_z >= 20) & (x.rf >= .2) & (x.f_ncyc >= 3)
    slow2 = (x.s_z >= 20) & (x.rs >= .2) & (x.s_ncyc >= 2)
    def sm(qq):
        if not np.isfinite(qq):
            return False
        for den in range(1, 13):
            num = round(qq * den)
            if 1 <= num <= 12 and abs(qq - num / den) / (num / den) <= 0.005:
                return True
        return False
    harm = fast & slow2 & x.q.map(sm); slow_only = slow2 & ~fast
    k = int((slow_only | harm).sum()); lo, hi = wilson(k, 300)
    add("A+B combined relaxed", "false", k, 300, k / 300, lo, hi)

    # mark tests (strict verdicts, classified only)
    for grp in ("A", "B"):
        x = v[(v.group == grp) & v.verdict.isin(["fast_only", "slow_only", "both", "harmonic_both", "neither_seen"])].copy()
        x["false"] = x.verdict.isin(["slow_only", "harmonic_both"])
        x["d6"] = np.abs(x.frequency / 4.0 - np.round(x.frequency / 4.0))
        for name, mask in [
            ("g_skewness > 4.5 (chosen on A)", x.g_skewness > 4.5),
            ("g_skewness > 3.5 (post-B)", x.g_skewness > 3.5),
            ("derived_primary_ecl_duration < 0.08 (post-B)", x.derived_primary_ecl_duration < 0.08),
            ("frequency within 0.03 of a 4/day multiple", x.d6 < 0.03),
        ]:
            add(f"mark {grp}", name, int((mask & x.false).sum()), int(x.false.sum()), np.nan, np.nan, np.nan,
                note=f"false positives {int((mask & ~x.false).sum())}/{int((~x.false).sum())}")

    # 1725 check
    c = pd.read_csv(OUT / "check_1725.csv")
    c = c.drop(columns=[x for x in c.columns if x.startswith("Unnamed")], errors="ignore")
    c.to_csv(TEAM / "wrong_laps_1725_check.csv", index=False)
    add("claude2 1725", "rows", len(c), 1725)
    for rc, k in c.row_class.value_counts(dropna=False).items():
        add("claude2 1725", f"slow-row class {rc}", int(k))
    add("claude2 1725", "marked g_skewness>4.5", int((c.g_skewness > 4.5).sum()), 1725)
    add("claude2 1725", "marked g_skewness>3.5", int((c.g_skewness > 3.5).sum()), 1725)
    add("claude2 1725", "derived_primary_ecl_duration<0.08", int((c.derived_primary_ecl_duration < .08).sum()), 1725)
    add("claude2 1725", "known 83 slow eclipsers inside 1725", int(c.known83.sum()), 1725)
    add("claude2 1725", "known 83 in 1725 with g_skewness>4.5", int((c.known83 & (c.g_skewness > 4.5)).sum()), int(c.known83.sum()))
    add("claude2 1725", "claude2 triple hits inside 1725", int(c.triplehit.sum()), 1725)
    add("claude2 1725", "claude2 triple hits with g_skewness>4.5", int((c.triplehit & (c.g_skewness > 4.5)).sum()), int(c.triplehit.sum()))
    ov = v[v.source_id.isin(c.gaia_dr4)]
    for verdict, k in ov.verdict.value_counts().items():
        add("claude2 1725 overlap with TESS samples", verdict, int(k), len(ov))

    pd.DataFrame(rows).to_csv(TEAM / "wrong_laps_summary.csv", index=False)

    # ---------- group counts table ----------
    cc = []
    # class x solution type (slow row)
    ct = pd.crosstab(slow.solution_type, slow.row_class, margins=True)
    for idx in ct.index:
        for col in ["same", "simple_multiple", "other"]:
            cc.append(dict(table="slow-row class x orbit type", row=idx, col=col, n=int(ct.loc[idx, col])))
    ct = pd.crosstab(slow.solution_type, slow.row_class, normalize="index")
    for idx in ct.index:
        for col in ["same", "simple_multiple", "other"]:
            cc.append(dict(table="slow-row class x orbit type (percent)", row=idx, col=col, n=round(float(ct.loc[idx, col]) * 100, 2)))
    # visits bins g_num_obs
    bins = [0, 60, 80, 100, 150, 1000]
    labels = ["21-59", "60-79", "80-99", "100-149", "150+"]
    slow = slow.copy()
    slow["vis_bin"] = pd.cut(slow.g_num_obs, bins=bins, labels=labels)
    ct = pd.crosstab(slow.vis_bin, slow.row_class, margins=True)
    for idx in ct.index:
        for col in ["same", "simple_multiple", "other"]:
            cc.append(dict(table="slow-row class x Gaia G visits (g_num_obs)", row=str(idx), col=col, n=int(ct.loc[idx, col])))
    ct = pd.crosstab(slow.vis_bin, slow.row_class, normalize="index")
    for idx in ct.index:
        for col in ["same", "simple_multiple", "other"]:
            cc.append(dict(table="slow-row class x Gaia G visits (percent)", row=str(idx), col=col, n=round(float(ct.loc[idx, col]) * 100, 2)))
    # orbit type x visit bins (other only)
    so = slow[slow.row_class == "other"]
    ct = pd.crosstab(so.solution_type, so.vis_bin, margins=True)
    for idx in ct.index:
        for col in ct.columns:
            cc.append(dict(table="other class x orbit type x visits g_num_obs", row=str(idx), col=str(col), n=int(ct.loc[idx, col])))
    pd.DataFrame(cc).to_csv(TEAM / "wrong_laps_group_counts.csv", index=False)

    print("summary rows", len(rows))
    print(pd.DataFrame(rows).head(20).to_string())


if __name__ == "__main__":
    main()
