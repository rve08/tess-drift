import csv
matches = list(csv.DictReader(open(r".\teams\grok\cache\published_third_stars\gaia_matches.csv", encoding="utf-8")))
rows = list(csv.DictReader(open(r".\teams\grok\published_third_stars.csv", encoding="utf-8")))
failed = [m for m in matches if m.get("fail")]
print("match failed", len(failed))
print("csv FAILED unique", len({r["star"] for r in rows if r["compare"]=="FAILED"}))
print("csv LAP_GE unique", len({r["star"] for r in rows if r["compare"]=="LAP_GE_3000"}))
fail_stars = {m["star"] for m in failed}
csv_fail = {r["star"] for r in rows if r["compare"]=="FAILED"}
print("match fail not csv FAILED", sorted(fail_stars - csv_fail)[:20], "n", len(fail_stars-csv_fail))
for s in sorted(fail_stars - csv_fail):
    comps = sorted({r["compare"] for r in rows if r["star"]==s})
    print(s, comps)
