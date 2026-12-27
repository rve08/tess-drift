"""Retry Gaia DR4 BH table and leftover catalogues for 38-grok-giant."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "giant_novelty"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GIANT = "5593826360487373696"
HOST = "vizier.cfa.harvard.edu"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def tap(sql: str, name: str) -> None:
    dest = CACHE / "gaia" / f"{name}.json"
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
            time.sleep(3 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


def vizier(source: str, extra: str, name: str) -> None:
    dest = CACHE / "vizier" / f"{name}.tsv"
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    tap(f"SELECT * FROM gaiadr4.bh_two_body_orbit WHERE source_id = {GIANT}", "dr4_bh")
    tap(
        "SELECT column_name FROM tap_schema.columns WHERE table_name = 'gaiadr4.bh_two_body_orbit'",
        "dr4_bh_cols",
    )
    cone = "-c=117.0976427%20-34.3848383&-c.rs=30"
    vizier("I/317", cone, "ppmxl_i317")
    vizier("I/146", cone, "ppm_i146b")
    vizier("III/168", cone, "be_iii168")
    vizier("J/A+AS/131/25", cone, "rvtau_as")


if __name__ == "__main__":
    main()
