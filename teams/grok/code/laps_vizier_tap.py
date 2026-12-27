"""CDS VizieR TAP lookup of Kostov K23/K25 catalogue rows, job 4-laps-novelty."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "vizier"
CACHE.mkdir(parents=True, exist_ok=True)
TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"

QUERIES = {
    "k23_targets": 'SELECT * FROM "J/MNRAS/527/3995/targets"',
    "k23_bincomp": 'SELECT * FROM "J/MNRAS/527/3995/bincomp"',
    "k25_table1": 'SELECT * FROM "J/AJ/171/29/table1"',
    "k25_table2": 'SELECT * FROM "J/AJ/171/29/table2"',
    "k22_table": 'SELECT * FROM "J/ApJS/259/66/table1"',
}


def fetch(query: str) -> tuple[int | None, str]:
    params = urllib.parse.urlencode(
        {
            "REQUEST": "doQuery",
            "LANG": "ADQL",
            "FORMAT": "json",
            "QUERY": query,
        }
    )
    url = TAP + "?" + params
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.5)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    return None, last or "fail"


def main() -> None:
    summary = []
    for name, query in QUERIES.items():
        code, body = fetch(query)
        path = CACHE / f"{name}.json"
        path.write_text(body, encoding="utf-8")
        summary.append({"name": name, "code": code, "bytes": len(body), "file": path.name})
        print(name, code, len(body))
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
