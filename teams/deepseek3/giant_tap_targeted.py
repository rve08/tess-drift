"""Targeted Gaia DR4 queries for the giant check, avoiding large scan queries."""
from __future__ import annotations

import pathlib
import time

import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "giant" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SID = 5593826360487373696

QUERIES = {
    "nss_two_body_orbit.csv": f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={SID}",
    "vari_classifier_result.csv": f"SELECT * FROM gaiadr4.vari_classifier_result WHERE source_id={SID}",
    "gaia_neighbours_30arcsec.csv": (
        "SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,"
        "pmra,pmdec,ruwe,phot_variable_flag,astrometry_origin "
        "FROM gaiadr4.gaia_source WHERE 1=CONTAINS("
        "POINT('ICRS',ra,dec),CIRCLE('ICRS',117.09764124322304,-34.384836204895265,0.0083333333))"
    ),
}

for name, sql in QUERIES.items():
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("exists", name, dest.stat().st_size, flush=True)
        continue
    for attempt in range(5):
        try:
            r = requests.get(
                TAP,
                params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                timeout=(20, 100),
            )
            print(name, r.status_code, len(r.content), flush=True)
            if r.status_code == 200 and len(r.text) > 20:
                dest.write_text(r.text, encoding="utf-8")
                break
            print(r.text[:300], flush=True)
        except Exception as exc:
            print("retry", name, repr(exc)[:200], flush=True)
        time.sleep(5 * (attempt + 1))
    else:
        print("FAILED", name, flush=True)
