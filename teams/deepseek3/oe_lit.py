"""57-ds3-a: literature/catalogue checks via SIMBAD and VizieR TAP."""
from __future__ import annotations

import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "lit"
OUT.mkdir(parents=True, exist_ok=True)
RA, DEC = 114.79744120531892, -1.8714502105018038


def get(name, url, params, timeout=180):
    r = requests.get(url, params=params, timeout=timeout)
    print("==", name, r.status_code, len(r.text), flush=True)
    (OUT / f"{name}.txt").write_text(r.text, encoding="utf-8", errors="replace")
    print(r.text[:1500].encode("ascii", "replace").decode(), flush=True)
    return r


def main():
    # SIMBAD objects within 2 arcsec + all identifiers
    q = ("SELECT basic.oid, basic.main_id, basic.otype, basic.ra, basic.dec, basic.sp_type, "
         "basic.V, basic.B, basic.J, basic.H, basic.K, ident.id "
         "FROM basic LEFT JOIN ident ON basic.oid = ident.oidref "
         "WHERE 1=CONTAINS(POINT('ICRS', basic.ra, basic.dec), "
         f"CIRCLE('ICRS', {RA}, {DEC}, 0.002))")
    r = get("simbad_objects", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
            {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    print("SIMBAD rows", len(r.text.splitlines()), flush=True)

    # VOTable made by SIMBAD? just try pandas
    try:
        d = pd.read_csv(OUT / "simbad_objects.txt")
        print(d.to_string()[:4000], flush=True)
    except Exception as exc:
        print("parse err", exc, flush=True)

    # VizieR VSX columns + cone
    vt = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
    r = get("vsx_columns",
            "http://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
            {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
             "QUERY": "SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='B/vsx/vsx'"})
    print(r.text[:1500], flush=True)
    qv = ("SELECT * FROM \"B/vsx/vsx\" WHERE 1=CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),"
          f"CIRCLE('ICRS',{RA},{DEC},0.003))")
    r = get("vsx_cone", vt, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": qv})
    print("VSX rows", len(r.text.splitlines()), flush=True)
    try:
        print(pd.read_csv(OUT / "vsx_cone.txt").to_string()[:4000], flush=True)
    except Exception as exc:
        print("vsx parse err", exc, flush=True)

    # which VizieR tables mention ASAS
    qa = ("SELECT table_name, description FROM TAP_SCHEMA.tables "
          "WHERE description LIKE '%ASAS%'")
    for url in ["http://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"]:
        try:
            r = get("vizier_asas_tables", url,
                    {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": qa})
            print(r.text[:2000], flush=True)
        except Exception as exc:
            print("asastables err", repr(exc)[:200], flush=True)


if __name__ == "__main__":
    main()
