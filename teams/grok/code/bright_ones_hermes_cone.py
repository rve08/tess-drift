"""HERMES TAP cone and name search for BV CMi."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "bright_ones" / "archives"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TAP = "https://mercatorvo.ster.kuleuven.be/tap/sync"


def tap(sql: str, dest: Path) -> None:
    url = TAP + "?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=" + urllib.parse.quote(sql)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def post_form(dest: Path) -> None:
    data = urllib.parse.urlencode(
        {
            "pos_ssa_location": "HD 65396",
            "sr_ssa_location": "2",
            "submit": "Go",
            "__nevow_form__": "genForm",
        }
    ).encode()
    try:
        req = urllib.request.Request(
            "https://mercatorvo.ster.kuleuven.be/hermes/q/web/form",
            data=data,
            headers={**UA, "Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print("POST", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("POST", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def main() -> None:
    tap(
        "SELECT TOP 20 ssa_targname, ssa_dateobs, ssa_dstitle FROM hermes.data "
        "WHERE ssa_targname LIKE '%65396%' OR ssa_targname LIKE '%38987%' "
        "OR ssa_targname LIKE '%BV%CMi%' OR ssa_targname LIKE '%BVCMI%'",
        CACHE / "hermes_tap_name.csv",
    )
    tap(
        "SELECT TOP 20 ssa_targname, ssa_dateobs, ssa_dstitle FROM hermes.data "
        "WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', 119.688213, 5.623261, 0.05))",
        CACHE / "hermes_tap_cone.csv",
    )
    post_form(CACHE / "hermes_form_post.html")


if __name__ == "__main__":
    main()
