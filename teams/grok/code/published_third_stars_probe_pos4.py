"""Probe OGLE ident query, VizieR ID lists, Gaia NSS columns."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str, data: bytes | None = None) -> None:
    dest = CACHE / name
    try:
        req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
        with urllib.request.urlopen(req, timeout=50) as resp:
            dest.write_bytes(resp.read())
        print(name, "ok", dest.stat().st_size, flush=True)
        text = dest.read_text(encoding="utf-8", errors="replace")
        lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
        for ln in lines[:8]:
            print(" ", ln[:180], flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ident&Star=OGLE-BLG-ECL-028238&-out.max=3",
        "ogle_ident.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=9777987,6669809&-out.max=5&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_list.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405&-out.max=1",
        "ogle_index.tsv",
    )
    sql = (
        "SELECT column_name FROM TAP_SCHEMA.columns "
        "WHERE table_name = 'gaiadr4.nss_two_body_orbit'"
    )
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "nss_cols.json",
        urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}).encode(),
    )


if __name__ == "__main__":
    main()
