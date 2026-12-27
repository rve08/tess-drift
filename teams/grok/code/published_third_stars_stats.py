"""Print comparison splits for the report."""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((ROOT / "published_third_stars.csv").open(encoding="utf-8")))

print("papers")
by_paper = defaultdict(Counter)
for r in rows:
    by_paper[r["paper"]][r["compare"]] += 1
    by_paper[r["paper"]]["n"] += 1
for paper, counts in by_paper.items():
    print(paper, dict(counts))

print("unique stars under 3000", len({r["star"] for r in rows if r["compare"] != "LAP_GE_3000"}))
print("unique with outer", len({r["star"] for r in rows if r["compare"] in {"SAME", "MULTIPLE", "OTHER"}}))

other = [r for r in rows if r["compare"] == "OTHER"]
for r in other:
    pub = float(r["lap_d"])
    gaia = float(r["gaia_outer_d"])
    r["_frac"] = abs(pub - gaia) / pub
other.sort(key=lambda r: r["_frac"], reverse=True)
print("OTHER by frac")
for r in other[:15]:
    print(r["star"], r["paper"][:24], r["lap_d"], r["gaia_outer_d"], f"{r['_frac']:.3f}", r["n_laps"])

print("first time sample")
ft = [r for r in rows if r["compare"] in {"SAME", "MULTIPLE"} and "FIRST_TIME" in r.get("note", "")]
print("first_time rows", len(ft), "unique", len({r["star"] for r in ft}))
print("agree rows", sum(1 for r in rows if r["compare"] in {"SAME", "MULTIPLE"}))
print("agree unique", len({r["star"] for r in rows if r["compare"] in {"SAME", "MULTIPLE"}}))
print("other unique", len({r["star"] for r in rows if r["compare"] == "OTHER"}))

print("hajdu outer")
for r in rows:
    if "Hajdu" in r["paper"] and r["compare"] in {"SAME", "MULTIPLE", "OTHER", "INNER ONLY"}:
        if r["compare"] != "INNER ONLY":
            print(r["star"], r["compare"], r["lap_d"], r["gaia_outer_d"])
print("hajdu compare", Counter(r["compare"] for r in rows if "Hajdu" in r["paper"]))
