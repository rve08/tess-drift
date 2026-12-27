"""Gaia DR4 two-body and multiple-orbit NSS queries."""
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
            print(name, body[:300].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(3 + attempt * 2)
    (CACHE / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print(name, "FAIL", last)


def main() -> None:
    query(
        "SELECT column_name FROM tap_schema.columns "
        "WHERE table_name = 'gaiadr4.nss_two_body_orbit'",
        "dr4_tbo_cols",
    )
    ids3 = "2274766275128228352,1616781928241415936,2213047255786256000"
    query(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids3})",
        "dr4_tbo3",
    )
    query(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        "FROM gaiadr4.nss_two_body_orbit "
        "WHERE source_id IN (4761540214820969216,4761540210523636608)",
        "dr4_tbo2",
    )
    query(
        "SELECT source_id, solution_type, period, period2 "
        f"FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({ids3})",
        "dr4_mult3b",
    )


if __name__ == "__main__":
    main()
