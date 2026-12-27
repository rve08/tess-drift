"""Probe one Gaia DR4 cone and NSS query."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "gaia"
CACHE.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def tap(sql: str, name: str) -> None:
    dest = CACHE / name
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    req = urllib.request.Request(TAP, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())
    payload = json.loads(dest.read_text(encoding="utf-8"))
    print(name, payload.get("data"), flush=True)


def main() -> None:
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        "WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 294.795500, 46.506451, 0.000555556))",
        "probe_cone.json",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error FROM gaiadr4.nss_two_body_orbit "
        "WHERE source_id IN (2126406946095572864)",
        "probe_nss.json",
    )


if __name__ == "__main__":
    main()
