"""Probe more position catalogues."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str, data: bytes | None = None) -> None:
    dest = CACHE / name
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=50) as resp:
            dest.write_bytes(resp.read())
        print(name, "ok", dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def tap(sql: str, name: str) -> None:
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        name,
        urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}).encode(),
    )


def main() -> None:
    tap(
        "SELECT TOP 20 table_name FROM TAP_SCHEMA.tables WHERE "
        "table_name LIKE '%kepler%' OR table_name LIKE '%tic%' OR "
        "table_name LIKE '%ogle%' OR table_name LIKE '%kic%'",
        "gaia_tables2.json",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/39/tic82&TIC=165550395&-out.max=3",
        "vizier_tic.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405&-c=OGLE-BLG-ECL-028238&-out.max=3",
        "vizier_ogle.tsv",
    )
    get(
        "https://simbad.u-strasbg.fr/simbad/sim-tap/sync",
        "simbad2.json",
        urllib.parse.urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "json",
                "QUERY": "SELECT TOP 1 ra, dec FROM basic",
            }
        ).encode(),
    )
    get(
        "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:KEPLER/url/missions/kepler/kic10/search.php",
        "mast_kic.txt",
    )


if __name__ == "__main__":
    main()
