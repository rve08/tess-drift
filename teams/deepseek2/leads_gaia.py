import io
import sys

import pandas as pd

sys.path.insert(0, "teams/deepseek2")
import gaia_get as gg

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 50)

KEYS = [
    "solution_id", "solution_type", "original_solution_types", "subtype",
    "period", "period_error", "t_periastron", "t_periastron_error",
    "eccentricity", "eccentricity_error", "inclination", "inclination_error",
    "arg_periastron", "arg_periastron_error", "pos_ascending_node",
    "pos_ascending_node_error", "semi_major_axis", "semi_major_axis_error",
    "significance", "gof", "flags", "m1", "m1_lower", "m1_upper", "m2",
    "m2_lower", "m2_upper", "combination_method", "m1_ref", "accel_par",
    "accel_par_error", "accel_perp", "accel_perp_error", "radial_velocity",
    "radial_velocity_error", "rv_nb_transits", "rv_nss", "rv_method_used",
    "rv_used", "astrometric_jitter", "tuwe",
]

for tic, sid in [("238878215", 4643798187526053632), ("76748236", 5422833168287906048)]:
    print("\n===== TIC", tic, "Gaia", sid)
    for tab in ["gaia_source", "nss_two_body_orbit", "nss_acceleration_astro",
                "nss_non_linear_spectro", "nss_masses", "nss_multiple_orbits"]:
        try:
            t = gg.query(
                f"SELECT * FROM gaiadr4.{tab} WHERE source_id={sid}",
                f"lead_{tic}_{tab}.csv",
            )
            d = pd.read_csv(io.StringIO(t))
            print("---", tab, len(d), list(d.columns)[:8])
            if tab == "gaia_source" and len(d):
                r = d.iloc[0]
                cols = ["source_id", "ra", "dec", "parallax", "parallax_error",
                        "phot_g_mean_mag", "bp_rp", "ruwe",
                        "astrometric_excess_noise", "astrometric_excess_noise_sig",
                        "astrometric_gof_al", "astrometric_n_good_obs_al",
                        "ipd_frac_multi_peak", "blended", "non_single_star",
                        "rv_nb_transits", "radial_velocity", "radial_velocity_error",
                        "teff", "logg", "phot_variable_flag", "distance_gspphot"]
                print({k: r[k] for k in cols if k in d.columns})
            if len(d) and tab != "gaia_source":
                for i, row in d.iterrows():
                    print("  row", i, {k: row[k] for k in KEYS
                                       if k in d.columns and pd.notna(row[k])})
                    if tab == "nss_two_body_orbit":
                        for k in ["temperature_primary", "temperature_secondary",
                                  "semi_amplitude_primary", "semi_amplitude_primary_error",
                                  "center_of_mass_velocity", "center_of_mass_velocity_error",
                                  "rv_n_obs_primary", "rv_n_good_obs_primary",
                                  "r_sphere_sum", "g_luminosity_ratio", "mass_ratio"]:
                            if k in d.columns and pd.notna(row[k]):
                                print("      ", k, "=", row[k])
        except Exception as exc:
            print(tab, "ERR", repr(exc)[:200])
