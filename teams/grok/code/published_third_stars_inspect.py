"""Inspect extracted rows and remaining paper tables."""
from __future__ import annotations

import csv
import importlib.util
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "ex", Path(__file__).with_name("published_third_stars_extract.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)

rows = list(csv.DictReader((ROOT / "published_third_stars.csv").open(encoding="utf-8")))
print("papers", Counter(r["paper"] for r in rows))
b16 = [r for r in rows if r["paper"].startswith("Borkovits et al. 2016")]
print("b16", len(b16), "no baseline", sum(1 for r in b16 if not r["baseline_d"]))
print("b16 inner>20", [r["star"] + " " + r["inner_period_d"] + " " + r["lap_d"] for r in b16 if r["inner_period_d"] and float(r["inner_period_d"]) > 20][:20])
print("b16 lap<10", [r["star"] + " " + r["lap_d"] for r in b16 if float(r["lap_d"]) < 10])

for name in ["borkovits2016.html", "borkovits2025b.html", "zasche2026a.html", "hajdu2022.html"]:
    path = ROOT / "cache" / "published_third_stars" / "arxiv" / name
    print("FILE", name)
    for i, table in enumerate(ex.parse_tables(path)):
        head = " | ".join(table[0][:8]) if table else ""
        if any(k in head.lower() for k in ("p_{2}", "p_{out}", "p_out", "outer", "p_3", "p_{3}")) or name != "borkovits2016.html":
            body = table[1] if len(table) > 1 else []
            print(i, "n", len(table), "head", head[:160], "row", body[:8])
