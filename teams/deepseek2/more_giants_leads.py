"""Build the lead/high-mass-function candidate table with Gaia stellar parameters."""
import pathlib
import numpy as np
import pandas as pd
from scipy.optimize import brentq

TEAM = pathlib.Path(__file__).resolve().parent
r = pd.read_csv(TEAM / "more_giants.csv")
if "p_rot_100k" not in r.columns:
    ref = pd.read_csv(TEAM / "more_giants_refined.csv")[["source_id", "p_rot_100k"]]
    r = r.merge(ref, on="source_id", how="left")
s = pd.read_csv(TEAM / "more_giants_sample.csv",
                usecols=["source_id", "solution_type", "period", "teff", "logg", "radius_flame",
                         "lum_flame", "mass_flame", "mass_gspphot", "distance_gspphot",
                         "ag_gspphot", "phot_variable_score", "phot_variable_best_class",
                         "inclination", "semi_major_axis", "phot_g_mean_mag"])
r = r.merge(s, on=["source_id", "solution_type", "period"], how="left", suffixes=("", "_s"))


def m2_from_fm(fm, m1, sini):
    if not np.isfinite(fm) or not np.isfinite(m1) or m1 <= 0:
        return np.nan
    f = fm * max(sini, 1e-3) ** 3
    fn = lambda m2: m2 ** 3 / (m1 + m2) ** 2 - f
    lo, hi = 1e-4, 500.0
    while fn(hi) < 0 and hi < 1e5:
        hi *= 2
    try:
        return brentq(fn, lo, hi)
    except Exception:
        return np.nan


m1 = r.mass_flame.where(np.isfinite(r.mass_flame), r.mass_gspphot)
sini = np.where(np.isfinite(r.inclination_s), np.sin(np.deg2rad(r.inclination_s)), 1.0)
r["m2_estimate"] = [m2_from_fm(fm, a, b) if np.isfinite(fm) and np.isfinite(a) and fm > 0 else np.nan
                    for fm, a, b in zip(r.fm_derived, m1, sini)]
sel = (r.lead_refined == True) | ((r.raw_hit == True) & (r.fm_derived > 0.5))
cols = ["source_id", "solution_type", "period", "eccentricity", "semi_amplitude_primary",
        "fm_derived", "m2_estimate", "mass_flame", "mass_gspphot", "teff_s", "logg",
        "radius_flame", "lum_flame", "phot_variable_score", "phot_variable_best_class",
        "absmag_g_gspphot", "phot_g_mean_mag", "depth", "sn", "width_days", "which",
        "n_laps_cov", "n_laps_dip", "p_rot", "p_rot_100k", "lead"]
out = r.loc[sel, cols].sort_values(["lead", "p_rot"], ascending=[False, True])
out.to_csv(TEAM / "more_giants_leads.csv", index=False)
print(out.to_string())
