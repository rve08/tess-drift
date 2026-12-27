"""Probe Gaia cross-match tables for KIC, TIC, OGLE."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def tap(sql: str, name: str) -> None:
    dest = CACHE / name
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    try:
        req = urllib.request.Request(TAP, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        payload = json.loads(dest.read_text(encoding="utf-8"))
        print(name, "n", len(payload.get("data") or []), payload.get("data"), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    tap(
        "SELECT TOP 20 table_name FROM TAP_SCHEMA.tables WHERE "
        "table_name LIKE '%kepler%' OR table_name LIKE '%tmass%' "
        "OR table_name LIKE '%neighbour%' OR table_name LIKE '%tic%'",
        "gaia_xmatch_tables.json",
    )
    tap(
        "SELECT TOP 3 original_ext_source_id, source_id FROM gaiadr3.kepler_best_neighbour "
        "WHERE original_ext_source_id = '2856960'",
        "gaia_kepler_one.json",
    )
    tap(
        "SELECT TOP 3 column_name FROM TAP_SCHEMA.columns "
        "WHERE table_name = 'gaiadr3.kepler_best_neighbour'",
        "gaia_kepler_cols.json",
    )


if __name__ == "__main__":
    main()
