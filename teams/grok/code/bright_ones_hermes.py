"""HERMES archive lookup for HD 65396 / BV CMi."""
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
    fetch("http://www.mercator.iac.es/instruments/hermes/archive", CACHE / "hermes_archive.html")
    fetch(
        "http://www.mercator.iac.es/instruments/hermes/archive?object=HD+65396",
        CACHE / "hermes_hd65396.html",
    )
    fetch(
        "http://www.mercator.iac.es/instruments/hermes/archive?target=HD65396",
        CACHE / "hermes_hd65396b.html",
    )
    q = urllib.parse.urlencode({"object": "HD 65396"})
    fetch(
        "http://www.mercator.iac.es/instruments/hermes/archive?" + q,
        CACHE / "hermes_hd65396c.html",
    )


if __name__ == "__main__":
    main()
