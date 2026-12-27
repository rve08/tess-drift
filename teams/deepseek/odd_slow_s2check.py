import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
import odd_slow_lib as L
from odd_slow_recheck import dip_in_window, wrap
from odd_slow_sapcheck import load_fluxes

r = pd.read_csv("teams/deepseek/cache/odd_slow/odd_slow_recheck.csv")
r = r[r.rank_all == 141].iloc[0]
s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False)
s = s[s.rank_all == 141].iloc[0]
print("TIC", int(r.tic), "source_id", int(r.source_id), "P", r.P_slow, "e", r.eccentricity,
      "omega", r.arg_periastron, "i", r.inclination_nss)
print("m1,m2,fluxratio", r.m1, r.m2, r.fluxratio, "parallax", r.parallax_nss,
      "a_arcsec", r.semi_major_axis, "rad", r.rad, "mass_tic", r.mass, "Teff", r.Teff)
print("s_phase", r.s_phase, "s_depth", r.s_depth, "s_width", r.s_width, "s_z", r.s_z, "s_ncyc", r.s_ncyc)
print("conj", r.conj1_phase, r.conj2_phase, "other", r.conj_other,
      "other_z", r.other_z, "other_depth", r.other_depth, "other_zexp", r.other_zexp,
      "date_err_d", r.date_err_d, "s_to_conj_d", r.s_to_conj_d)
print("geom b", r.geom_b_rsun, "sum", r.geom_sum_rsun, "geom_must", r.geom_must,
      "secwin z", r.sec_in_window_z, "depth", r.sec_in_window_depth,
      "slow_multi", r.slow_multi, "slow_gaia_date", r.slow_gaia_date,
      "phase_match", r.phase_match, "anch_match", r.anch_match)
print("cycle depths", r.pc_full_depths, "T14", r.T14_full_d, "W", r.W_full_bins)

res = load_fluxes(int(r.tic), float(s.ra), float(s.dec))
for key in ("ks", "sap"):
    if res[key] is None: continue
    t, y, sec = res[key]
    sigma = L.robust_sigma(y)
    for label, yy in (("dip", y), ("bright", -y)):
        sigd = max(float(r.date_err_d), 0.01 * r.P_slow)
        b = dip_in_window(t, yy, sec, r.P_slow, r.conj_other, 2 * sigd / r.P_slow, sigma)
        print(key, label, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in b.items()})
    sd = L.dip_full(t, y, sec, r.P_slow)
    print(key, "fold", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in sd.items()})
