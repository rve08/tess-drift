"""Gaia DR4 NSS queries with DR4 column names. 3+2 stars, two requests at a time."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "clocks" / "gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def query(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / f"{name}.json").write_text(body, encoding="utf-8")
            print(name, body[:240].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(3 + attempt * 2)
    (CACHE / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print(name, "FAIL", last)


def main() -> None:
    query(
        "SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.nss%'",
        "dr4_nss_tables_all",
    )
    query(
        "SELECT column_name FROM tap_schema.columns "
        "WHERE table_name = 'gaiadr4.nss_multiple_orbits'",
        "dr4_mult_cols",
    )
    ids3 = "2274766275128228352,1616781928241415936,2213047255786256000"
    query(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids3})",
        "dr4_acc3b",
    )
    query(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (4761540214820969216,4761540210523636608)",
        "dr4_acc2b",
    )


if __name__ == "__main__":
    main()
