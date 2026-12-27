"""Retry VizieR CFA tables that failed on the first pass."""
from __future__ import annotations

import time
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "vizier"
HOST = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}

SOURCES = [
    ("J/MNRAS/455/4136", "retry_borkovits2016_index"),
    ("J/MNRAS/455/4136/table3", "retry_borkovits2016_t3"),
    ("J/AJ/147/45/table4", "retry_conroy2014_t4"),
    ("J/MNRAS/485/2562/table6", "retry_hajdu2019_t6"),
    ("J/A+A/685/A43/table1", "retry_mitnyan2024_t1"),
    ("J/A+A/695/A209", "retry_borkovits2025_index"),
    ("J/A+A/703/A153", "retry_borkovits2025b_index"),
    ("J/MNRAS/509/246", "retry_hajdu2022_index"),
    ("J/A+A/643/A130/stars", "retry_zasche2020_stars"),
    ("J/A+A/683/A158", "retry_zasche2024_index"),
    ("2016yCat..74554136B", "retry_ycat_borkovits2016"),
    ("2014yCat..51470045C", "retry_ycat_conroy2014"),
    ("2022yCat..74852562H", "retry_ycat_hajdu2019"),
]


def main() -> None:
    for source, name in SOURCES:
        dest = CACHE / f"{name}.tsv"
        url = f"{HOST}?-source={source}&-out.max=5000"
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as resp:
                dest.write_bytes(resp.read())
            text = dest.read_text(encoding="utf-8", errors="replace")
            ok = "RESOURCE=" in text and "RESOURCE=\n" not in text and "not currently reachable" not in text
            print(name, dest.stat().st_size, "ok" if ok else "empty_or_error", flush=True)
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
            print(name, "FAIL", exc, flush=True)
        time.sleep(0.4)


if __name__ == "__main__":
    main()
