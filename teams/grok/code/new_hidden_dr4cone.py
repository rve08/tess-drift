"""Gaia DR4 cone for TIC 152177726. Short stdout."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden" / "gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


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


def show(name: str) -> None:
    text = (CACHE / f"{name}.json").read_text(encoding="utf-8", errors="replace")
    if not text.startswith("{"):
        print(name, text[:80], flush=True)
        return
    payload = json.loads(text)
    meta = [m["name"] for m in payload.get("metadata") or []]
    print(name, "n", len(payload.get("data") or []), flush=True)
    for row in payload.get("data") or []:
        rec = {meta[i]: row[i] for i in range(min(len(meta), len(row)))}
        print(" ", rec, flush=True)


def main() -> None:
    tap(
        "SELECT TOP 3 source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        "WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 170.19989, -40.19518, 0.003)) "
        "ORDER BY phot_g_mean_mag",
        "dr4_cone_152",
    )
    show("dr4_cone_152")
    cone = CACHE / "dr4_cone_152.json"
    if cone.exists() and cone.read_text(encoding="utf-8").startswith("{"):
        payload = json.loads(cone.read_text(encoding="utf-8"))
        ids = [str(row[0]) for row in payload.get("data") or []]
        if ids:
            tap(
                "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
                f"WHERE source_id IN ({','.join(ids)})",
                "dr4_eb_cone_152",
            )
            show("dr4_eb_cone_152")
            tap(
                "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
                f"WHERE source_id IN ({','.join(ids)})",
                "dr4_nss_cone_152",
            )
            show("dr4_nss_cone_152")


if __name__ == "__main__":
    main()
