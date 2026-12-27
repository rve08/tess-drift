"""Gaia DR4 lookups for TIC 152177726 under its DR4 source id. Short stdout."""
from __future__ import annotations

import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden" / "gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SID = "5383865857729655168"


def tap(sql: str, name: str) -> None:
    dest = CACHE / f"{name}.json"
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


def main() -> None:
    tap(
        f"SELECT source_id, solution_type, period, eccentricity FROM gaiadr4.nss_two_body_orbit WHERE source_id = {SID}",
        "dr4_nss_152b",
    )
    tap(
        f"SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary WHERE source_id = {SID}",
        "dr4_eb_152b",
    )
    tap(
        f"SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro WHERE source_id = {SID}",
        "dr4_acc_152b",
    )
    tap(
        f"SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro WHERE source_id = {SID}",
        "dr4_nls_152b",
    )
    tap(
        f"SELECT source_id, best_class_name FROM gaiadr4.vari_classifier_result WHERE source_id = {SID}",
        "dr4_class_152b",
    )
    print("done 152b", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
