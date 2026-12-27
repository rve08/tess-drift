import csv
from collections import Counter

rows = list(csv.DictReader(open(r".\teams\grok\published_third_stars.csv", encoding="utf-8")))
print("rows", len(rows))
under = [r for r in rows if r["compare"] != "LAP_GE_3000"]
print("under3000", len(under), Counter(r["compare"] for r in under))

def frac(r):
    try:
        p = float(r["lap_d"])
        g = float(r["gaia_outer_d"])
    except ValueError:
        return -1
    return abs(g - p) / p

other = [r for r in under if r["compare"] == "OTHER"]
other.sort(key=frac, reverse=True)
seen = []
for r in other:
    if r["star"] not in seen:
        seen.append(r["star"])
        print("OTHER", r["star"], r["paper"][:40], r["lap_d"], r["lap_err_d"], r["gaia_outer_d"], r["gaia_outer_err_d"], r["gaia_solution"], r["dr3_outer_d"], r["n_laps"], f"{frac(r):.3f}")
    if len(seen) >= 12:
        break

print("--- KIC 4244929 ---")
for r in rows:
    if r["star"] == "KIC 4244929":
        print(r["paper"], r["lap_d"], r["lap_err_d"], r["gaia_outer_d"], r["compare"], r["note"][:80])

print("--- TIC 356014478 ---")
for r in rows:
    if r["star"] == "TIC 356014478":
        print(r["paper"], r["lap_d"], r["lap_err_d"], r["gaia_outer_d"], r["dr3_outer_d"], r["compare"])

print("--- KIC 5039441 ---")
for r in rows:
    if "5039441" in r["star"] or "170740143" in r["star"]:
        print(r["paper"], r["star"], r["lap_d"], r["gaia_outer_d"], r["compare"])

print("--- unique ---")
ustars = {}
for r in under:
    ustars.setdefault(r["star"], []).append(r)
print("unique under", len(ustars))
outer_u = [s for s, rs in ustars.items() if any(x["compare"] in ("SAME", "MULTIPLE", "OTHER") for x in rs)]
agree_u = [s for s, rs in ustars.items() if any(x["compare"] in ("SAME", "MULTIPLE") for x in rs)]
other_u = [s for s, rs in ustars.items() if any(x["compare"] == "OTHER" for x in rs) and not any(x["compare"] in ("SAME", "MULTIPLE") for x in rs)]
print("unique with outer", len(outer_u), "agree unique", len(agree_u), "other-only unique", len(other_u))
ft = [r for r in under if "FIRST_TIME" in r["note"]]
print("first_time rows", len(ft), "unique", len({r["star"] for r in ft}))
print("failed unique", len({r["star"] for r in rows if r["compare"] == "FAILED"}))
print("failed rows under", sum(1 for r in under if r["compare"] == "FAILED"))
print("papers", Counter(r["paper"] for r in rows))
print("under by paper", Counter(r["paper"] for r in under))
