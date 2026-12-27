"""Gaia DR3 NSS two-body periods for the 32 empty-published lap stars. 3 IDs per request."""
from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "gaia"
CACHE.mkdir(parents=True, exist_ok=True)
CSV_PATH = Path(__file__).resolve().parents[3] / "teams" / "claude" / "shared" / "quad_laps.csv"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def ids() -> list[str]:
    out = []
    seen = set()
    with CSV_PATH.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["tic"] in seen:
                continue
            seen.add(row["tic"])
            if not (row.get("published_outer_period_d") or "").strip():
                out.append(row["gaia_dr4"])
    return out


def query(sql: str) -> tuple[int | None, str]:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.6)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    return None, last or "fail"


def main() -> None:
    source_ids = ids()
    summary = []
    for i in range(0, len(source_ids), 3):
        batch = source_ids[i : i + 3]
        inlist = ",".join(batch)
        sql = (
            "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
            "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (" + inlist + ")"
        )
        code, body = query(sql)
        dest = CACHE / f"nss3_{i//3}.json"
        dest.write_text(body, encoding="utf-8")
        print("nss", batch, code, body[:180].replace("\n", " "))
        summary.append({"batch": batch, "code": code, "file": dest.name})
        sql2 = (
            "SELECT source_id, non_single_star, ruwe, phot_g_mean_mag "
            "FROM gaiadr3.gaia_source WHERE source_id IN (" + inlist + ")"
        )
        code2, body2 = query(sql2)
        dest2 = CACHE / f"src3_{i//3}.json"
        dest2.write_text(body2, encoding="utf-8")
        print("src", batch, code2, body2[:180].replace("\n", " "))
        summary.append({"batch": batch, "code": code2, "file": dest2.name})
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
