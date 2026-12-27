"""Gaia DR4 EB periods for the 100 long-eclipse stars. Short stdout."""
from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses" / "gaia"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def tap(sql: str, dest: Path) -> bool:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    return False


def main() -> None:
    stars = list(csv.DictReader(CSV_IN.open(encoding="utf-8")))
    ids = [s["gaia_dr4"] for s in stars]
    ok = fail = 0
    hits = 0
    for i in range(0, len(ids), 3):
        batch = ids[i : i + 3]
        dest = CACHE / f"dr4eb_{i//3:03d}.json"
        sql = (
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            f"WHERE source_id IN ({','.join(batch)})"
        )
        if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
            good = True
        else:
            good = tap(sql, dest)
        if good:
            ok += 1
            hits += len(json.loads(dest.read_text(encoding="utf-8")).get("data", []))
        else:
            fail += 1
        if (i // 3) % 10 == 0:
            print("dr4eb", i // 3, "ok", ok, "fail", fail, "hits", hits, flush=True)
        time.sleep(0.4)
    print("done dr4eb ok", ok, "fail", fail, "hits", hits, flush=True)


if __name__ == "__main__":
    main()
