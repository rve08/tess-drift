"""HERMES TAP cone for BV CMi."""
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
    tap("SELECT table_name FROM tap_schema.tables", CACHE / "hermes_all_tables.csv")
    tap(
        "SELECT column_name FROM tap_schema.columns WHERE table_name LIKE 'hermes%'",
        CACHE / "hermes_columns.csv",
    )
    fetch("https://mercatorvo.ster.kuleuven.be/hermes/q/web/form", CACHE / "hermes_form.html")
    fetch(
        "https://mercatorvo.ster.kuleuven.be/hermes/q/web/form?location=HD+65396&radius=2&submit=Go",
        CACHE / "hermes_form_hd.html",
    )


if __name__ == "__main__":
    main()
