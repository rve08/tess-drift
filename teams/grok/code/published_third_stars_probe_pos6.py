"""Probe fallback position services while VizieR CFA is down."""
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
        print(name, "ok", dest.stat().st_size, dest.read_text(encoding="utf-8", errors="replace")[:180].replace("\n", " | "), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source=V/133/kic&KIC=9777987&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "cds_kic.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=9777987&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "cfa_kic_retry.tsv",
    )
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "gaia_kic.json",
        urllib.parse.urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "json",
                "QUERY": "SELECT TOP 3 table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%kepler_best%'",
            }
        ).encode(),
    )
    get(
        "https://exofop.ipac.caltech.edu/tess/target.php?id=9777987&json",
        "exofop_kic_wrong.json",
    )
    get("https://archive.stsci.edu/kepler/kic10/search.php?kic=9777987&action=Search", "mast_kic.html")
    get(
        "https://ogledb.astrouw.edu.pl/~ogle/OCVS/getobj.php?star=OGLE-BLG-ECL-028238&field=BLG",
        "ogle_star.html",
    )


if __name__ == "__main__":
    main()
