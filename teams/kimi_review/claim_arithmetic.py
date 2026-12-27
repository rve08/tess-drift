"""Small independent arithmetic checks for review/kimi_review2.md."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).parent / "claim_arithmetic.json"
C = 299792.458
RSUN_AU = 0.00465047


def kepler_a(masses, p_days):
    return (sum(masses) * (p_days / 365.25) ** 2) ** (1 / 3)


def orbit_scales(a_pair, p_days, e, i_deg):
    a_sini_seconds = a_pair * 499.004784 * math.sin(math.radians(i_deg))
    k = 2 * math.pi * a_sini_seconds * C / (p_days * 86400 * math.sqrt(1 - e**2))
    return {"ltt_seconds": a_sini_seconds, "K_kms": k}


result = {}

# V548 Cyg: delays give M_AB/M_C directly; astrometry gives the absolute scale.
mab, mc, pyr, e, inc, plx = 4.62, 2.26, 5.52, 0.415, 41.5, 1.688
a = kepler_a([mab, mc], pyr * 365.25)
aab, ac = a * mc / (mab + mc), a * mab / (mab + mc)
result["v548cyg"] = {
    "delay_ratio_expected": mab / mc,
    "relative_a_AU": a,
    "angular_relative_orbit_mas": a * plx,
    "pair_a_AU": aab,
    "third_a_AU": ac,
    "pair": orbit_scales(aab, pyr * 365.25, e, inc),
    "third": orbit_scales(ac, pyr * 365.25, e, inc),
    "minimum_mutual_inclination_deg": 84.5 - inc,
    "one_of_400_naive_p": 1 / 400,
    "one_of_400_plus_one_p": 2 / 401,
    "at_least_one_among_17_naive_p": 1 - (1 - 1 / 400) ** 17,
}

# Tilted systems: independently reconstruct the tabulated scales from Kepler.
tilted = {}
with (ROOT / "teams/claude/chat5/tilted_orbits.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
for tic in ("260502102", "141685465", "373915220"):
    rr = [r for r in rows if r["tic"] == tic and (tic != "141685465" or r["solution"] == "same direction")]
    val = {r["quantity"]: float(r["median"]) for r in rr}
    masses = [val["star 1 (Suns, prior)"], val["star 2 (Suns, prior)"], val["third star (Suns)"]]
    p = val["outer period (d)"]
    a = kepler_a(masses, p)
    aab = a * masses[2] / sum(masses)
    scales = orbit_scales(aab, p, val["outer stretch"], val["tilt of the outer orbit to the sky (deg)"])
    tilted[tic] = {
        "total_mass": sum(masses), "a_recomputed_AU": a,
        "a_reported_AU": val["outer orbit, half long axis (AU)"],
        "pair_a_recomputed_AU": aab,
        "pair_a_reported_AU": val["orbit of the pair (AU)"],
        "scales_recomputed": scales,
        "K_reported": val["speed of the pair (km/s)"],
        "ltt_reported": val["light delay, half swing (s)"],
    }
result["tilted"] = tilted
result["tilted_inconsistencies"] = {
    "141685465_period_change_days": 2789.5723 - 2669,
    "141685465_period_fractional_change": 2789.5723 / 2669 - 1,
    "373915220_preposition_median_days": 3226,
    "373915220_final_days": 2440.4,
    "373915220_below_preposition_68pct_days": 2682 - 2440.4,
}

# TIC 26542657: use final report values and independently compute the frozen
# solution's mutual inclination from its two poles and node difference.
ma, mb, mc, p1, p2, e2 = 1.30, 0.71, 0.76, 11.005, 577.83, 0.482
aout = kepler_a([ma, mb, mc], p2)
aab = aout * mc / (ma + mb + mc)
with (ROOT / "teams/claude/chat2/data/SPOILER_three_body_solutions.json").open() as f:
    sol = json.load(f)
d = dict(zip(sol["names"], sol["solutions"][0]))
i1, i2, dom = d["i1"], d["i2"], d["dOm"]
mutual = math.degrees(math.acos(math.cos(i1) * math.cos(i2) + math.sin(i1) * math.sin(i2) * math.cos(dom)))
result["tic26542657"] = {
    "inner_a_AU": kepler_a([ma, mb], p1),
    "outer_relative_a_AU": aout,
    "outer_pair_a_AU": aab,
    "outer_pericenter_AU": aout * (1 - e2),
    "pair_scales_at_i89": orbit_scales(aab, p2, e2, 89),
    "sum_AB_radii_AU": (2.19 + 0.69) * RSUN_AU,
    "central_transit_C_on_A_light_loss": 0.92 * (0.76 / 2.19) ** 2,
    "occultation_C_light_loss": 0.044,
    "mutual_inclination_recomputed_deg": mutual,
    "positions_minus_joint_period_days": 570 - 577.83,
    "asassn_scale_sigma_from_one": (1.36 - 1) / 0.31,
}

# Second-pair arithmetic and the one non-unique rhythm.
result["second_pairs"] = {
    "350622185_period_ratio": 2.62050 / 1.1686,
    "298264838_separate_light_wave_ratio": 1 / (1 - 0.092),
    "298264838_ratio_minus_prediction_sigma": (1.15 - 1 / (1 - 0.092)) / 0.03,
    "177118376_phase_error_seconds": 0.0028 * 0.6455515 * 86400,
    "177118376_raw_depth_percent": 0.78 * 0.433,
    "177118376_separation_AU": 0.47 * (1 / 1.084e-3),
    "177118376_proper_motion_speed_kms": 0.2 * 4.74047 / 1.084,
    "177118376_minimum_bound_mass_solar": (0.2 * 4.74047 / 1.084 / 29.7847) ** 2 * 430 / 2,
    "177118376_two_in_200_upper_p": 1 / 201,
    "358018610_eclipse_duty_cycle_each": (3.4 / 24) / 8.809950,
}

with OUT.open("w") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
