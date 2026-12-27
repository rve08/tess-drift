import io
import sys

import pandas as pd

sys.path.insert(0, "teams/deepseek2")
import gaia_get as gg

KEYS = [
    "solution_id", "solution_type", "subtype", "period", "period_error",
    "t_periastron", "t_periastron_error", "eccentricity", "eccentricity_error",
    "inclination", "inclination_error", "arg_periastron", "arg_periastron_error",
    "pos_ascending_node", "semi_major_axis", "semi_major_axis_error",
    "significance", "gof", "flags", "m1", "m1_lower", "m1_upper", "m2",
    "m2_lower", "m2_upper", "combination_method", "m1_ref",
    "first_derivative_velocity", "first_derivative_velocity_error",
    "second_derivative_velocity", "second_derivative_velocity_error",
    "mean_velocity", "mean_velocity_error", "rv_n_obs_primary",
    "rv_n_good_obs_primary", "semi_amplitude_primary",
    "semi_amplitude_primary_error", "center_of_mass_velocity",
    "rv_used", "astrometric_jitter", "tuwe", "rv_nb_transits",
]


for tic, sid in [("249892331", 452517621170612352), ("143603179", 6662483011927900928)]:
    print("\n===== TIC", tic, "Gaia", sid)
    for rel in ("gaiadr4", "gaiadr3"):
        for tab in ["gaia_source", "nss_two_body_orbit", "nss_acceleration_astro",
                    "nss_non_linear_spectro", "nss_masses"]:
            try:
                t = gg.query(
                    f"SELECT * FROM {rel}.{tab} WHERE source_id={sid}",
                    f"short_{tic}_{rel}_{tab}.csv",
                )
                d = pd.read_csv(io.StringIO(t))
                print("---", rel, tab, len(d))
                if tab == "gaia_source" and len(d):
                    r = d.iloc[0]
                    cols = ["source_id", "ra", "dec", "parallax", "parallax_error",
                            "phot_g_mean_mag", "bp_rp", "ruwe",
                            "astrometric_excess_noise", "astrometric_excess_noise_sig",
                            "astrometric_gof_al", "astrometric_n_good_obs_al",
                            "ipd_frac_multi_peak", "ipd_frac_high_gof", "blended",
                            "non_single_star", "rv_nb_transits", "radial_velocity",
                            "radial_velocity_error", "phot_variable_flag",
                            "phot_variable_best_class", "teff", "logg",
                            "distance_gspphot", "rv_amplitude_robust",
                            "rv_chisq_pvalue", "rv_renormalised_gof",
                            "fraction_double_lined", "rv_assumed_sb2",
                            "rv_method_used", "vbroad", "vbroad_error"]
                    print({k: r[k] for k in cols if k in d.columns})
                if len(d) and tab != "gaia_source":
                    for i, row in d.iterrows():
                        print("  row", i, {k: row[k] for k in KEYS
                                           if k in d.columns and pd.notna(row[k])})
            except Exception as exc:
                print(rel, tab, "ERR", repr(exc)[:150])
