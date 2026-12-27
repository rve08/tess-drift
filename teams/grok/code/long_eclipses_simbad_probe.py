"""Probe SIMBAD endpoints. Short stdout."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses" / "simbad"
UA = {"User-Agent": "tess-drift-grok/1.0"}
CACHE.mkdir(parents=True, exist_ok=True)

urls = {
    "id_cds": "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=V1177+Cas&submit=submit+id",
    "id_strasbg": "https://simbad.u-strasbg.fr/simbad/sim-id?Ident=V1177+Cas&submit=submit+id",
    "id_harvard": "https://simbad.harvard.edu/simbad/sim-id?Ident=V1177+Cas&submit=submit+id",
    "coo_http_cds": "http://simbad.cds.unistra.fr/simbad/sim-coo?Coord=51.21108+70.55631&Radius=30&Radius.unit=arcsec&submit=submit+query",
    "sesame": "https://cds.u-strasbg.fr/cgi-bin/nph-sesame/-oxp/SNV?V1177%20Cas",
    "tap_cds": "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
    "vizier_simbad": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/simbad&-c=51.21108%2070.55631&-c.rs=30&-out.max=5",
}

for name, url in urls.items():
    dest = CACHE / f"probe2_{name}.txt"
    try:
        if name == "tap_cds":
            data = urllib.parse.urlencode(
                {
                    "REQUEST": "doQuery",
                    "LANG": "ADQL",
                    "FORMAT": "json",
                    "QUERY": "SELECT TOP 3 main_id, ra, dec, otype FROM basic WHERE main_id = 'V* V1177 Cas'",
                }
            ).encode()
            req = urllib.request.Request(url, data=data, method="POST", headers=UA)
        else:
            req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read()
        dest.write_bytes(body)
        print(name, "ok", len(body), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, type(exc).__name__, str(exc)[:80], flush=True)
