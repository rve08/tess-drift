"""Download remaining VizieR tables that the retry showed exist."""
from __future__ import annotations

import time
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "vizier"
HOST = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}

SOURCES = [
    ("J/MNRAS/455/4136/table2", "retry_borkovits2016_t2"),
    ("J/MNRAS/455/4136/table4", "retry_borkovits2016_t4"),
    ("J/MNRAS/455/4136/table5", "retry_borkovits2016_t5"),
    ("J/MNRAS/455/4136/table6", "retry_borkovits2016_t6"),
    ("J/MNRAS/455/4136/table7", "retry_borkovits2016_t7"),
    ("J/MNRAS/455/4136/table8", "retry_borkovits2016_t8"),
    ("J/MNRAS/485/2562/table1", "retry_hajdu2019_t1"),
    ("J/MNRAS/485/2562/table2", "retry_hajdu2019_t2"),
    ("J/MNRAS/485/2562/table3", "retry_hajdu2019_t3"),
    ("J/MNRAS/485/2562/table4", "retry_hajdu2019_t4"),
    ("J/MNRAS/485/2562/table5", "retry_hajdu2019_t5"),
    ("J/A+A/683/A158/table1", "retry_zasche2024_t1"),
    ("J/A+A/683/A158/table3", "retry_zasche2024_t3"),
    ("J/A+A/685/A43", "retry_mitnyan2024_index"),
    ("J/A+A/695/A209/table3", "retry_borkovits2025_t3"),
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
            ok = "#Table" in text or ("RESOURCE=" in text and "RESOURCE=\n" not in text)
            err = "Error=" in text
            print(name, dest.stat().st_size, "err" if err else ("ok" if ok else "empty"), flush=True)
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
            print(name, "FAIL", exc, flush=True)
        time.sleep(0.4)


if __name__ == "__main__":
    main()
