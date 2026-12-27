"""Download VizieR CFA tables for 59-grok-b."""
from __future__ import annotations

import time
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "vizier"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

SOURCES = [
    ("J/MNRAS/455/4136", "cfa_borkovits2016_index"),
    ("J/MNRAS/455/4136/table2", "cfa_borkovits2016_t2"),
    ("J/MNRAS/455/4136/table3", "cfa_borkovits2016_t3"),
    ("J/MNRAS/455/4136/table4", "cfa_borkovits2016_t4"),
    ("J/MNRAS/455/4136/table5", "cfa_borkovits2016_t5"),
    ("J/MNRAS/455/4136/table6", "cfa_borkovits2016_t6"),
    ("J/MNRAS/455/4136/table7", "cfa_borkovits2016_t7"),
    ("J/MNRAS/455/4136/table8", "cfa_borkovits2016_t8"),
    ("J/AJ/147/45", "cfa_conroy2014_index"),
    ("J/AJ/147/45/table3", "cfa_conroy2014_t3"),
    ("J/AJ/147/45/table4", "cfa_conroy2014_t4"),
    ("J/MNRAS/485/2562", "cfa_hajdu2019_index"),
    ("J/MNRAS/485/2562/table1", "cfa_hajdu2019_t1"),
    ("J/MNRAS/485/2562/table6", "cfa_hajdu2019_t6"),
    ("J/MNRAS/485/2562/table7", "cfa_hajdu2019_t7"),
    ("J/A+A/685/A43", "cfa_mitnyan2024_index"),
    ("J/A+A/685/A43/table1", "cfa_mitnyan2024_t1"),
    ("J/A+A/685/A43/table2", "cfa_mitnyan2024_t2"),
    ("J/A+A/685/A43/table3", "cfa_mitnyan2024_t3"),
    ("J/A+A/685/A43/table4", "cfa_mitnyan2024_t4"),
    ("J/A+A/685/A43/table5", "cfa_mitnyan2024_t5"),
    ("J/A+A/695/A209", "cfa_borkovits2025_index"),
    ("J/A+A/703/A153", "cfa_borkovits2025b_index"),
    ("J/MNRAS/509/246", "cfa_hajdu2022_index"),
    ("J/A+A/643/A130", "cfa_zasche2020_index"),
    ("J/A+A/683/A158", "cfa_zasche2024_index"),
]


def fetch(source: str, name: str) -> None:
    dest = CACHE / f"{name}.tsv"
    url = f"{HOST}?-source={source}&-out.max=5000"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
        print("GET", name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    for source, name in SOURCES:
        fetch(source, name)
        time.sleep(0.25)
    print("DONE vizier", flush=True)


if __name__ == "__main__":
    main()
