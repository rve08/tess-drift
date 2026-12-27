"""68-ds-a: attach the slowest NSS orbit row (Gaia DR4) to the selected sample."""
from __future__ import annotations

import pathlib
import sys

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM / "pylibs_wronglaps"))

COLS = ["source_id", "solution_type", "period", "period_error", "t_periastron",
        "t_periastron_error", "eccentricity", "eccentricity_error", "inclination",
        "inclination_error", "arg_periastron", "arg_periastron_error", "semi_major_axis",
        "semi_major_axis_error", "phot_g_n_obs", "phot_g_n_good_obs", "rv_n_obs_primary",
        "rv_n_good_obs_primary", "rv_n_obs_secondary", "rv_used", "semi_amplitude_primary",
        "mass_function", "ra", "dec", "parallax", "parallax_error", "mass_ratio",
        "temperature_primary", "temperature_ratio", "fill_factor_primary",
        "fill_factor_secondary", "g_luminosity_ratio", "eclipse_time_primary",
        "eclipse_time_secondary", "eclipse_duration_primary", "eclipse_duration_secondary",
        "significance", "gof", "bic", "astrometric_n_obs_al", "n_edge_observations",
        "largest_gap_in_phase", "center_of_mass_velocity", "flags"]


def main():
    s = pd.read_csv(OUT / "odd_slow_sample300.csv")
    n = pd.read_parquet(TEAM / "cache" / "wrong_laps" / "nss_in_eb.parquet", columns=COLS)
    sl = n.sort_values(["source_id", "period"]).groupby("source_id").tail(1).copy()
    m = s.merge(sl, on="source_id", how="left", suffixes=("", "_nss"))
    m.to_csv(OUT / "sample_gaia.csv", index=False)
    print("merged", len(m), "with slow row", int(m.period_error.notna().sum() or m.t_periastron.notna().sum()))
    print(m[["period", "period_error", "t_periastron", "t_periastron_error", "eccentricity",
             "inclination", "arg_periastron", "arg_periastron_error", "semi_major_axis",
             "mass_function", "semi_amplitude_primary", "mass_ratio", "rv_n_obs_primary"]]
          .describe().round(2).to_string())
    print(m.solution_type.value_counts().to_string())


if __name__ == "__main__":
    main()
