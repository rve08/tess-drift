"""Summarize control statistics, rematches, and a compact ranking table."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).parent

controls = []
for lo, hi in [(9, 11), (11, 13), (13, 15)]:
    with (HERE / f"gaia_control_{lo}_{hi}.csv").open(newline="") as h:
        row = next(csv.DictReader(h))
    controls.append({"bin": f"{lo}-{hi}", "n": int(row["n_stars"]), "orbital": int(row["n_orbital"])})
n = sum(r["n"] for r in controls)
k = sum(r["orbital"] for r in controls)
p = k / n
z = 1.959963984540054
den = 1 + z*z/n
center = (p + z*z/(2*n)) / den
half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
# Probability of at least the observed 41 Orbital solutions among about 250
# candidates under the field rate (Poisson binomial approximation not needed).
logcdf = float("-inf")
terms = []
for x in range(0, 41):
    terms.append(math.comb(250, x) * p**x * (1-p)**(250-x))
prob_41_or_more = max(0.0, 1 - sum(terms))
stats = {
    "controls": controls, "n": n, "orbital": k, "rate": p,
    "wilson95": [center-half, center+half],
    "expected_among_250": 250*p,
    "expected_prorated_among_32_of_41": 250*p*32/41,
    "probability_at_least_41_under_field_rate": prob_41_or_more,
}

with (HERE / "gaia_rematch5_selected.csv").open(newline="") as h:
    selected = list(csv.DictReader(h))
with (HERE / "gaia_rematch5.csv").open(newline="") as h:
    archive = {r["source_id"]: r for r in csv.DictReader(h)}
checks = []
for r in selected:
    a = archive[r["gaia_dr4"]]
    checks.append({
        "tic": r["tic"],
        "period_difference_d": float(a["period"]) - float(r["P_out_d"]),
        "tperi_recomputed_btjd_tcb": 936.875 + float(a["t_periastron"]),
        "tperi_difference_d": 936.875 + float(a["t_periastron"]) - float(r["t_peri_btjd_tcb"]),
        "photocentre_difference_mas": float(a["semi_major_axis"]) - float(r["photocentre_a_mas"]),
    })
stats["rematches"] = checks
with (HERE / "quad_laps_summary.json").open("w") as h:
    json.dump(stats, h, indent=2)

with (HERE / "quad_laps_metrics.csv").open(newline="") as h:
    rows = list(csv.DictReader(h))
lines = [
    "| Rank | TIC | P (d) | e | q/a_in | M4 (Sun) | Triage | Reason |",
    "|---:|---|---:|---:|---:|---:|---|---|",
]
for r in rows:
    reason = r["flags"]
    if reason == "none":
        reason = f"no screen flag; S={float(r['significance']):.1f}"
    lines.append(
        f"| {r['rank']} | {r['tic']} | {float(r['P_out_d']):.1f} | {float(r['e']):.2f} | "
        f"{float(r['q_over_inner']):.1f} | {float(r['mass_equal4']):.1f} | {r['category']} | {reason} |"
    )
(HERE / "quad_laps_table.md").write_text("\n".join(lines) + "\n")
print(json.dumps(stats, indent=2))
