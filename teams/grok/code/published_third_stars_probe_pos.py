"""Probe position services for one KIC, one TIC, one OGLE star."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"
CACHE.mkdir(parents=True, exist_ok=True)


def get(url: str, name: str, data: bytes | None = None, headers: dict | None = None) -> None:
    dest = CACHE / name
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        print(name, "ok", dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    sql = (
        "SELECT TOP 3 id, ra, dec FROM ident JOIN basic ON ident.oidref = basic.oid "
        "WHERE ident.id = 'KIC 9777987'"
    )
    get(
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
        "simbad_kic.json",
        urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}).encode(),
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic10&-c=KIC%209777987&-out.max=5",
        "vizier_kic.tsv",
    )
    get(
        "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/catalogs/tic/tic_v8/tic_dec90_00N/tic_dec87_00N_88_00N.csv",
        "mast_dummy.txt",
    )
    tap = (
        "SELECT TOP 5 table_name FROM TAP_SCHEMA.tables "
        "WHERE table_name LIKE '%kepler%' OR table_name LIKE '%tic%' OR table_name LIKE '%ogle%'"
    )
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "gaia_tables.json",
        urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": tap}).encode(),
    )
    get(
        "https://exofop.ipac.caltech.edu/tess/target.php?id=165550395&json",
        "exofop_tic.json",
    )


if __name__ == "__main__":
    main()
