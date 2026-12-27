import csv
from collections import Counter

rows = list(csv.DictReader(open(r".\teams\grok\published_third_stars.csv", encoding="utf-8")))
under = [r for r in rows if r["compare"] != "LAP_GE_3000"]
print("unique OTHER", len({r["star"] for r in under if r["compare"] == "OTHER"}))
print("unique SAME or MULTIPLE", len({r["star"] for r in under if r["compare"] in ("SAME", "MULTIPLE")}))
print("unique with any outer compare", len({r["star"] for r in under if r["compare"] in ("SAME", "MULTIPLE", "OTHER")}))
print("failed unique all", len({r["star"] for r in rows if r["compare"] == "FAILED"}))
print("failed unique under", len({r["star"] for r in under if r["compare"] == "FAILED"}))

# paper split
for paper in sorted({r["paper"] for r in rows}):
    c = Counter(r["compare"] for r in rows if r["paper"] == paper)
    print(paper[:50], dict(c))

print("--- MULTIPLE ---")
for r in under:
    if r["compare"] == "MULTIPLE":
        print(r["star"], r["paper"][:40], r["lap_d"], r["lap_err_d"], r["gaia_outer_d"], r["gaia_solution"], r["note"][:60])

print("--- under1 SAME ---")
for r in under:
    if r["compare"] == "SAME" and r.get("n_laps"):
        try:
            if float(r["n_laps"]) < 1:
                print(r["star"], r["paper"][:30], r["lap_d"], r["gaia_outer_d"], r["n_laps"])
        except ValueError:
            pass
