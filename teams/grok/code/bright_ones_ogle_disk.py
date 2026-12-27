"""OGLE-III Galactic disk EB cones for 16-novelty-bright-ones."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "bright_ones" / "vizier"
UA = {"User-Agent": "tess-drift-grok/1.0"}
CONES = [
    ("321147653", "119.688213", "+5.623261"),
    ("113923709", "113.776408", "-32.434633"),
    ("130688176", "281.157320", "+9.847110"),
    ("57917637", "4.551746", "+33.852330"),
    ("24886311", "97.302046", "-10.708762"),
    ("288623219", "43.742370", "+47.316361"),
    ("200769617", "50.537442", "-52.936203"),
    ("58038690", "284.299851", "-0.545916"),
]


def main() -> None:
    for tic, ra, dec in CONES:
        dest = CACHE / f"ogle3_disk_{tic}.tsv"
        url = (
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AcA/63/115&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5"
        )
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                dest.write_bytes(resp.read())
            print("GET", dest.name, dest.stat().st_size)
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
            print("GET", dest.name, "FAIL", type(exc).__name__)
        time.sleep(0.2)


if __name__ == "__main__":
    main()
