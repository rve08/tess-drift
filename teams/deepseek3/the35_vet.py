"""54-ds3-a part 2: vet the 35 too-dim third bodies (rule_the_35.md, section 1).

Reads the 35 flag1_robust rows of right_measure_194.csv + the Gaia DR4 VIMO
tables, applies V1/V2/V3 and writes the35_vet.csv.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
DEEP = TEAM.parent / "deepseek" / "cache" / "gaia_194"


def main():
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    orb = pd.read_csv(DEEP / "vimo_orbits.csv", dtype={"source_id": str})
    gs = pd.read_csv(DEEP / "vimo_gaia_source.csv", dtype={"source_id": str})
    f = r[r.flag1_robust == True].copy()
    keep = ["source_id", "rank_right", "orbit_significance", "period_d",
            "period_err_d", "rel_P", "P_in_d", "primary_depth", "secondary_depth",
            "Mpair_lo", "Mpair_hi", "M3_lo", "M3_mid", "M3_hi", "beta3_mid",
            "dim1_mag", "dim1_robust_mag", "M_Gtot", "sig_MG", "bp_rp_0",
            "Teff_gaia", "is_known_control"]
    out = f[keep].copy()
    o = orb[["source_id", "flags", "gof", "efficiency", "significance",
             "astrometric_n_obs_al", "astrometric_n_good_obs_al",
             "eccentricity", "eccentricity_error", "inclination",
             "inclination_error", "arg_periastron", "arg_periastron_error",
             "t_periastron", "t_periastron_error", "semi_major_axis",
             "semi_major_axis_error", "largest_gap_in_phase",
             "n_sucessive_empty_bins", "bootstrap_probability",
             "n_significant_periods", "highest_peaks_ratio"]]
    out = out.merge(o, on="source_id", how="left", suffixes=("", "_orb"))
    g2 = gs[["source_id", "logg", "teff", "bp_rp", "mh",
             "ruwe", "ipd_frac_multi_peak", "ipd_frac_odd_win",
             "astrometric_excess_noise", "astrometric_gof_al",
             "phot_variable_best_class", "phot_variable_flag",
             "radial_velocity", "rv_nb_transits"]].copy()
    out = out.merge(g2, on="source_id", how="left")

    # V1: weak Gaia orbit
    out["V1_sig"] = out.significance < 10
    out["V1_long"] = out.period_d > 2009.0
    out["V1_relP"] = out.rel_P > 0.20
    out["weak_orbit"] = out.V1_sig | out.V1_long | out.V1_relP

    # V2: evolved pair (deepseek1's evolved_or_compact_brightness_flag)
    out["V2_logg"] = out.logg < 3.5
    out["V2_col"] = out.bp_rp_0 > 1.5
    out["V2_MG"] = out.M_Gtot < -1.0
    out["evolved"] = out.V2_logg | out.V2_col | out.V2_MG

    # V3: neighbour flag from the Gaia source quality columns
    out["V3_ipd"] = (out.ipd_frac_multi_peak > 0) | (out.ipd_frac_odd_win > 0)
    out["V3_ruwe"] = out.ruwe > 1.4
    out["neighbour_flag"] = out.V3_ipd | out.V3_ruwe

    out["stay"] = ~(out.weak_orbit | out.evolved | out.neighbour_flag)
    out.to_csv(TEAM / "the35_vet.csv", index=False)
    print("n", len(out), "stay", int(out.stay.sum()))
    print("weak_orbit", int(out.weak_orbit.sum()),
          " (sig<10 %d, P>2009 %d, relP>.2 %d)" %
          (out.V1_sig.sum(), out.V1_long.sum(), out.V1_relP.sum()))
    print("evolved", int(out.evolved.sum()),
          " (logg %d, col %d, MG %d)" %
          (out.V2_logg.sum(), out.V2_col.sum(), out.V2_MG.sum()))
    print("neighbour", int(out.neighbour_flag.sum()),
          " (ipd %d, ruwe %d)" % (out.V3_ipd.sum(), out.V3_ruwe.sum()))
    print(out[out.stay][["rank_right", "source_id", "significance",
                         "period_d", "Mpair_lo", "Mpair_hi", "M3_mid",
                         "beta3_mid", "dim1_mag", "dim1_robust_mag",
                         "logg", "bp_rp_0", "M_Gtot", "ruwe"]].to_string(index=False))


if __name__ == "__main__":
    main()
