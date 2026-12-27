"""Ask Gaia TAP whether a Kepler neighbour table exists."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"
sql = "SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%kepler%'"
data = urllib.parse.urlencode(
    {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
).encode()
req = urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=data, method="POST")
try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode())
    print(payload.get("data"), flush=True)
    (CACHE / "gaia_kepler_tables.json").write_text(json.dumps(payload), encoding="utf-8")
except Exception as exc:  # noqa: BLE001
    print("FAIL", type(exc).__name__, exc, flush=True)
