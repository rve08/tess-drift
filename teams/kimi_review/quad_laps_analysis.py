"""Physical triage of unpublished Gaia lap times; no large downloads."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INFILE = ROOT / "teams/claude/shared/quad_laps.csv"
OUTFILE = Path(__file__).parent / "quad_laps_metrics.csv"


def f(row, key):
    return float(row[key])


with INFILE.open(newline="") as h:
    rows = [r for r in csv.DictReader(h) if not r["published_outer_period_d"].strip()]

out = []
for r in rows:
    p = f(r, "P_out_d")
    plx = f(r, "parallax_mas")
    aphot = f(r, "photocentre_a_mas")
    e = f(r, "e")
    pin = max(f(r, "pair_A_d"), f(r, "pair_B_d"))
    # No extinction correction is available. For a main-sequence screen use
    # M_T,sun=4.1 and L proportional to M^3.5. Four equal stars maximize the
    # total mass for a fixed total luminosity under this convex relation.
    abs_mt = f(r, "tmag") - 10 + 5 * math.log10(plx)
    lum = 10 ** (0.4 * (4.1 - abs_mt))
    m_dom = lum ** (1 / 3.5)
    m_equal = 4 * (lum / 4) ** (1 / 3.5)
    aphot_au = aphot / plx
    m_min = aphot_au**3 / (p / 365.25) ** 2
    aout = (m_equal * (p / 365.25) ** 2) ** (1 / 3)
    ain = ((m_equal / 2) * (pin / 365.25) ** 2) ** (1 / 3)
    q_over_ain = aout * (1 - e) / ain
    annual = min(
        ((abs(p - n * 365.25), f"{n} yr") for n in range(1, 6)),
        key=lambda x: x[0],
    )
    annual_fraction = min(
        ((abs(p - 365.25 / n), f"1/{n} yr") for n in range(2, 5)),
        key=lambda x: x[0],
    )
    if annual_fraction[0] < annual[0]:
        annual = annual_fraction
    p_relerr = f(r, "P_out_err") / p
    a_relerr = f(r, "photocentre_a_err") / aphot
    sig = f(r, "significance")
    gof = f(r, "gof") if r["gof"].strip() else float("nan")
    flags = []
    if q_over_ain < 3:
        flags.append("pericenter<3 inner orbits")
    elif q_over_ain < 5:
        flags.append("marginal hierarchy")
    if m_min > 2 * m_equal:
        flags.append("photocentre needs >2x luminous mass")
    elif m_min > m_equal:
        flags.append("photocentre mass high")
    if sig < 8:
        flags.append("low Gaia significance")
    if p_relerr > 0.10:
        flags.append("period error>10%")
    if a_relerr > 0.20:
        flags.append("photocentre error>20%")
    if f(r, "incl_err") > 10:
        flags.append("inclination weak")
    if not (0 <= gof <= 20):
        flags.append("gof outside 0..20")
    if annual[0] < max(10, 0.03 * p):
        flags.append("near " + annual[1])
    if p > 2200:
        flags.append("longer than Gaia baseline")
    if r["gaia_solution"] != "Orbital":
        flags.append(r["gaia_solution"])
    # Transparent triage score, not a posterior probability.
    score = 100
    score -= 35 if sig < 5 else 20 if sig < 8 else 10 if sig < 12 else 0
    score -= 40 if p_relerr > .3 else 25 if p_relerr > .1 else 10 if p_relerr > .03 else 0
    score -= 25 if a_relerr > .5 else 15 if a_relerr > .2 else 5 if a_relerr > .1 else 0
    score -= 10 if f(r, "incl_err") > 10 else 5 if f(r, "incl_err") > 5 else 0
    score -= 10 if not (0 <= gof <= 20) else 5 if gof > 10 else 0
    score -= 60 if q_over_ain < 2 else 35 if q_over_ain < 3 else 20 if q_over_ain < 5 else 5 if q_over_ain < 8 else 0
    score -= 50 if m_min > 2 * m_equal else 20 if m_min > m_equal else 5 if m_min > .7 * m_equal else 0
    score -= 15 if annual[0] < max(10, .03 * p) else 0
    score -= 20 if p > 2200 else 10 if p > 1900 else 0
    if r["gaia_solution"] != "Orbital":
        score -= 30
    out.append({
        "tic": r["tic"], "P_out_d": p, "P_err": f(r, "P_out_err"),
        "P_relerr": p_relerr, "e": e, "pair_long_d": pin,
        "period_ratio": p / pin, "q_over_inner": q_over_ain,
        "abs_MT_no_extinction": abs_mt, "lum_tess_sun": lum,
        "mass_dominant": m_dom, "mass_equal4": m_equal,
        "mass_min_photocentre": m_min, "mass_min_over_equal": m_min / m_equal,
        "aout_equal_AU": aout, "ain_long_AU": ain,
        "photocentre_a_AU": aphot_au,
        "significance": sig, "gof": gof,
        "a_relerr": a_relerr, "incl_err": f(r, "incl_err"),
        "annual_distance_d": annual[0], "annual_alias": annual[1],
        "score": max(0, round(score)), "flags": "; ".join(flags) or "none",
        "gaia_dr4": r["gaia_dr4"], "solution": r["gaia_solution"],
    })

for r in out:
    if r["score"] < 40 or r["solution"] != "Orbital":
        r["category"] = "very doubtful"
    elif r["score"] < 70 or r["significance"] < 8:
        r["category"] = "doubtful"
    elif r["score"] < 90:
        r["category"] = "plausible"
    else:
        r["category"] = "solid triage"
out.sort(key=lambda r: (-r["score"], -r["significance"], r["P_relerr"]))
for i, r in enumerate(out, 1):
    r["rank"] = i
    r["category"] = r["category"]

fields = list(out[0])
with OUTFILE.open("w", newline="") as h:
    w = csv.DictWriter(h, fieldnames=fields)
    w.writeheader()
    w.writerows(out)
print("unpublished rows", len(out))
for r in sorted(out, key=lambda x: -x["score"]):
    print(r["tic"], "score", r["score"], "P", round(r["P_out_d"], 1),
          "q/ain", round(r["q_over_inner"], 2),
          "Mmin/Meq", round(r["mass_min_over_equal"], 2), r["flags"])
