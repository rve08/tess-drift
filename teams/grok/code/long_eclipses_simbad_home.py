"""Probe SIMBAD home and a few remaining URLs. Short stdout."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses" / "simbad"
UA = {"User-Agent": "tess-drift-grok/1.0"}
urls = {
    "home_cds": "https://simbad.cds.unistra.fr/simbad/",
    "home_strasbg": "https://simbad.u-strasbg.fr/simbad/",
    "home_harvard": "https://simbad.harvard.edu/simbad/",
    "script_cds": "https://simbad.cds.unistra.fr/simbad/sim-script?submit=submit+script&script=format+object+%22%25IDLIST%28V1177+Cas%29%22",
    "vizier_basic": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/simbad/basic&-c=51.21108%2070.55631&-c.rs=30&-out.max=5",
    "vizier_iden": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/simbad/basic&Ident=V1177%20Cas&-out.max=5",
}
for name, url in urls.items():
    dest = CACHE / f"probe3_{name}.txt"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=18) as resp:
            body = resp.read()
        dest.write_bytes(body)
        print(name, "ok", len(body), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, type(exc).__name__, str(exc)[:90], flush=True)
