"""Query the public HERMES VO portal for BV CMi."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "bright_ones" / "archives"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def main() -> None:
    fetch("https://mercatorvo.ster.kuleuven.be/", CACHE / "hermes_vo.html")
    fetch(
        "https://mercatorvo.ster.kuleuven.be/search?location=HD+65396&radius=2",
        CACHE / "hermes_vo_hd.html",
    )
    fetch(
        "https://mercatorvo.ster.kuleuven.be/__search/?location=119.688213+5.623261&radius=2",
        CACHE / "hermes_vo_cone.html",
    )
    q = (
        "SELECT TOP 20 ssa_targname, ssa_dstitle, ssa_dateObs "
        "FROM ivoa.obscore WHERE ssa_targname LIKE '%65396%' OR ssa_targname LIKE '%38987%' "
        "OR ssa_targname LIKE '%BV%CMi%'"
    )
    fetch(
        "https://mercatorvo.ster.kuleuven.be/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
        + urllib.parse.quote(q),
        CACHE / "hermes_tap.csv",
    )
    fetch(
        "http://mercatorvo.ster.kuleuven.be/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
        + urllib.parse.quote(
            "SELECT TOP 5 table_name FROM tap_schema.tables"
        ),
        CACHE / "hermes_tap_tables.csv",
    )


if __name__ == "__main__":
    main()
