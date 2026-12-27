"""Retry Gaia NSS and acceleration queries for 5-clocks-novelty."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "clocks" / "gaia"
CACHE.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def query(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            (CACHE / f"{name}.json").write_text(body, encoding="utf-8")
            print(name, code, body[:220].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(3 + attempt * 2)
    (CACHE / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print(name, "FAIL", last)


def main() -> None:
    ids = "2274766275128228352,1616781928241415936,2213047255786256000,4761540214820969216"
    query(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr3_nss_retry",
    )
    query(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        "dr3_acc_retry",
    )
    query(
        "SELECT TOP 5 table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.nss%'",
        "dr4_nss_tables",
    )
    query(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr4_nss_retry",
    )


if __name__ == "__main__":
    main()
