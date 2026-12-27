"""Gaia DR3 acceleration / non-linear NSS for lap stars with NSS flag but no two-body period."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = [
    "5243829651635260544",  # 370440624
    "3015122880664449024",  # 24700485
    "4728114305421574528",  # 207137124
    "2162313418466852096",  # 273919067
    "6060833930032002176",  # 412074304
]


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
    inlist = ",".join(IDS)
    for name, sql in [
        (
            "acc",
            "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ("
            + inlist
            + ")",
        ),
        (
            "nl",
            "SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro WHERE source_id IN ("
            + inlist
            + ")",
        ),
        (
            "nss2",
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ("
            + inlist
            + ")",
        ),
    ]:
        code, body = query(sql)
        dest = CACHE / f"{name}_nssflag.json"
        dest.write_text(body, encoding="utf-8")
        print(name, code, body[:400].replace("\n", " "))


if __name__ == "__main__":
    main()
