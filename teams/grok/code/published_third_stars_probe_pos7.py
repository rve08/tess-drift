"""Probe faster KIC/OGLE/TIC position sources."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str, data: bytes | None = None) -> None:
    dest = CACHE / name
    try:
        req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        text = dest.read_text(encoding="utf-8", errors="replace")
        print(name, "ok", dest.stat().st_size, text[:160].replace("\n", " | "), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "gaia_kepler.json",
        urllib.parse.urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "json",
                "QUERY": (
                    "SELECT TOP 3 original_ext_source_id, source_id "
                    "FROM gaiadr3.kepler_best_neighbour "
                    "WHERE original_ext_source_id IN ('9777987','2856960')"
                ),
            }
        ).encode(),
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=2856960&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_2856960_retry.tsv",
    )
    get(
        "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/cgi-bin/kic/kic10search.py?kic=2856960",
        "mast_api.txt",
    )


if __name__ == "__main__":
    main()
