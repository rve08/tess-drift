"""56-ds-b-seventy-one-turners: clean table, k2 needed, model comparison.

Reads the 71 stars with turns==True from turning_orbits.csv.  Adds Gaia DR3
FLAME masses/ages, GR, tidal units at k2=1 (equal stars, synchronous aligned),
the k2 required to explain the measured turning, and the comparison with the
Claret (2019) solar-Z k2 model grid.
"""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
LIT = TEAM / "cache" / "turners_lit"


def load_models():
    p = LIT / "vizier" / "claret2019_z0134_m1.5_7.tsv"
    lines = p.read_text(encoding="utf-8").splitlines()
    hi = next(i for i, l in enumerate(lines) if l.startswith("Mi\t"))
    df = pd.read_csv(p, sep="\t", skiprows=hi, comment=None)
    df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]
    for c in ["Mi", "Age", "Mass", "logk2"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.dropna(subset=["Mi", "Age", "logk2"])


def main():
    t = pd.read_csv(TEAM / "turning_orbits.csv")
    tt = t[t["turns"] == True].copy().reset_index(drop=True)
    ap = pd.read_csv(LIT / "gaia_ap_71.csv")
    tt = tt.merge(ap, on="source_id", how="left")
    models = load_models()

    tt["full_turn_yr"] = 360.0 / tt.turn_deg_yr.abs()
    tt["full_turn_err_yr"] = tt.full_turn_yr * tt.turn_err_deg_yr / tt.turn_deg_yr.abs()
    tt["lap_d"] = tt.P_d
    tt["stretch_e"] = tt.e

    # geometry quality:  (a) omega not near 0/180; (b) both independent width
    # asymmetry measures (TESS half-widths `es`, catalogue full durations
    # `es_cat`) agree in sign and within a factor 3.
    tt["es_ratio"] = tt.es.abs() / tt.es_cat.abs().replace(0, np.nan)
    tt["sign_agree"] = np.sign(tt.es) == np.sign(tt.es_cat)
    good = (~tt.geometry_sensitive) & tt.sign_agree & tt.es_ratio.between(1 / 3, 3)
    tt["geom_good"] = good
    tt["geom_class"] = np.where(tt.geometry_sensitive, "edge (|omega|<10 or >170)",
                         np.where(good, "good", "width_asymmetry_disagrees"))

    # Mass used for GR: Gaia DR3 FLAME mass when available (characteristic mass
    # of the blended system), otherwise 2 Msun.  GR is a tiny part of the total
    # for almost all rows, so this choice barely changes k2.
    tt["mass_used_msun"] = tt.mass_flame.fillna(2.0)
    tt["mass_source"] = np.where(tt.mass_flame.notna(), "Gaia DR3 FLAME", "assumed 2 Msun")
    tt["gr_deg_yr"] = tt.gr_max_deg_yr * (tt.mass_used_msun / 20.0) ** (2.0 / 3.0)

    # tidal term at k2=1, equal stars, synchronous and aligned:
    # tidal_max in turning_orbits.csv is k2=0.1 one-big-star (0.8 Rsum); the
    # equal-star total is 0.19073 of it at k2=0.1, hence 1.9073 * tidal_max at
    # k2=1.  (The code in turn_analyze.py uses exactly this configuration.)
    tt["tide_k2_1_deg_yr"] = 1.9073 * tt.tidal_max_deg_yr
    tt["tide_k2_001_deg_yr"] = 0.01 * tt.tide_k2_1_deg_yr
    tt["k2_needed"] = (tt.turn_deg_yr.abs() - tt.gr_deg_yr) / tt.tide_k2_1_deg_yr
    tt["k2_needed_err"] = tt.turn_err_deg_yr / tt.tide_k2_1_deg_yr
    # Honest error incl. the spread between the two independent geometry
    # routes (TESS half-width asymmetry `turn_deg_yr` vs catalogue full
    # duration `turn_cat_deg_yr`); half their difference is used as the 1-sigma
    # geometry systematic.
    tt["turn_err_geom_deg_yr"] = 0.5 * (tt.turn_cat_deg_yr - tt.turn_deg_yr).abs()
    tt["turn_err_total_deg_yr"] = np.hypot(tt.turn_err_deg_yr, tt.turn_err_geom_deg_yr)
    tt["k2_needed_err_total"] = tt.turn_err_total_deg_yr / tt.tide_k2_1_deg_yr
    tt["full_turn_err_total_yr"] = tt.full_turn_yr * tt.turn_err_total_deg_yr / tt.turn_deg_yr.abs()
    tt["left_after_gr_tide001_deg_yr"] = tt.turn_deg_yr.abs() - tt.gr_deg_yr - tt.tide_k2_001_deg_yr
    tt["left_over_gr_plus_tide001"] = tt.turn_deg_yr.abs() / (tt.gr_deg_yr + tt.tide_k2_001_deg_yr)

    # Claret (2019) solar-Z model grid: nearest Mi and nearest age in log.
    logk2m = []
    mage = []
    mmi = []
    for _, r in tt.iterrows():
        if pd.notna(r.mass_flame) and pd.notna(r.age_flame):
            q = models.copy()
            q["dmi"] = (q["Mi"] - r.mass_flame).abs()
            mi_near = q.loc[q.dmi.idxmin(), "Mi"]
            q = q[q.Mi == mi_near].copy()
            q["dage"] = (np.log10(q.Age.clip(lower=1.0)) - np.log10(max(r.age_flame * 1e9, 1.0))).abs()
            row = q.loc[q.dage.idxmin()]
            logk2m.append(row.logk2); mage.append(row.Age / 1e9); mmi.append(row.Mi)
        else:
            logk2m.append(np.nan); mage.append(np.nan); mmi.append(np.nan)
    tt["claret2019_logk2_nearest"] = logk2m
    tt["claret2019_age_gyr_nearest"] = mage
    tt["claret2019_Mi_nearest"] = mmi
    tt["k2_model_needed_ratio"] = tt.k2_needed / (10.0 ** tt.claret2019_logk2_nearest)

    cols_first = ["tic", "lap_d", "P_d", "stretch_e", "e", "omega_deg",
                  "turn_deg_yr", "turn_err_deg_yr",
                  "turn_sig", "full_turn_yr", "full_turn_err_yr", "n_sectors_used",
                  "turn_err_geom_deg_yr", "turn_err_total_deg_yr",
                  "full_turn_err_total_yr", "span_yr", "geom_good", "geom_class",
                  "geometry_sensitive",
                  "es", "es_cat", "es_ratio", "sizesum_over_a", "mass_flame",
                  "age_flame", "mass_used_msun", "mass_source", "gr_deg_yr",
                  "tide_k2_1_deg_yr", "tide_k2_001_deg_yr", "k2_needed",
                  "k2_needed_err", "k2_needed_err_total", "left_after_gr_tide001_deg_yr",
                  "left_over_gr_plus_tide001", "tidal_max_deg_yr",
                  "gr_max_deg_yr", "expected_max_deg_yr", "ratio_to_expected",
                  "turn_cat_deg_yr", "ratio_cat", "claret2019_logk2_nearest",
                  "claret2019_age_gyr_nearest", "claret2019_Mi_nearest",
                  "k2_model_needed_ratio", "turns_3x", "fast_p4", "fast_cat",
                  "gaia_third", "outer_orbit_periods", "gaia_accel", "ruwe",
                  "ra", "dec", "gmag"]
    rest = [c for c in tt.columns if c not in cols_first]
    tt = tt[cols_first + rest]
    tt = tt.sort_values(["geom_good", "turn_sig"], ascending=[False, False]).reset_index(drop=True)
    tt.insert(0, "turner_rank", range(1, len(tt) + 1))
    tt.to_csv(TEAM / "seventy_one_turners.csv", index=False)

    print("rows", len(tt), "good geometry", int(tt.geom_good.sum()),
          "edge", int(tt.geometry_sensitive.sum()),
          "width disagreement", int((tt.geom_class == "width_asymmetry_disagrees").sum()))
    print("\nk2_needed (good geometry):")
    g = tt[tt.geom_good]
    print(g.k2_needed.describe(percentiles=[.1, .25, .5, .75, .9]).to_string())
    print("with Gaia mass+age & good:",
          int((g.mass_flame.notna() & g.age_flame.notna()).sum()))
    print("\nClaret comparison rows:")
    cmp = tt[tt.geom_good & tt.k2_needed.notna() & tt.claret2019_logk2_nearest.notna()].copy()
    cmp["model_k2"] = 10 ** cmp.claret2019_logk2_nearest
    print(cmp[["tic", "mass_flame", "age_flame", "k2_needed", "k2_needed_err",
               "claret2019_Mi_nearest", "claret2019_age_gyr_nearest",
               "claret2019_logk2_nearest", "model_k2", "k2_model_needed_ratio"]]
          .to_string(index=False))
    print("\nmodel k2 < needed:", int((cmp.model_k2 < cmp.k2_needed).sum()), "of", len(cmp))
    print("within factor 2:", int((cmp.k2_model_needed_ratio.between(0.5, 2)).sum()))
    print("median ratio", float(cmp.k2_model_needed_ratio.median()))
    print("\nall 46 good geometry: k2_needed<0.01:", int((g.k2_needed < 0.01).sum()),
          "0.01-0.05:", int(g.k2_needed.between(0.01, 0.05).sum()),
          ">0.05:", int((g.k2_needed > 0.05).sum()))
    print("\nfastest / highest turn:")
    print(tt.sort_values("turn_deg_yr", ascending=False)[
        ["tic", "P_d", "e", "turn_deg_yr", "turn_err_deg_yr", "full_turn_yr",
         "n_sectors_used", "geom_class", "k2_needed"]].head(20).to_string(index=False))


if __name__ == "__main__":
    main()
