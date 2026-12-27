"""ADS searches for ZTF names found in VizieR."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "triple_eclipses_known" / "ads"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
QUERIES = [
    ("ztf_320829443", 'collection:astronomy AND full:"ZTFJ180657.55+274127.6"'),
    ("ztf_141875983", 'collection:astronomy AND full:"ZTFJ135307.00+543629.8"'),
]


def main() -> None:
    for name, q in QUERIES:
        dest = CACHE / f"finish_{name}.json"
        params = urllib.parse.urlencode({"q": q, "fl": "bibcode,title,year", "rows": 10})
        req = urllib.request.Request(
            "https://api.adsabs.harvard.edu/v1/search/query?" + params,
            headers={"Authorization": "Bearer " + TOKEN, "User-Agent": "tess-drift-grok/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                payload = json.loads(resp.read().decode())
            rec = {
                "q": q,
                "numFound": payload.get("response", {}).get("numFound"),
                "docs": [
                    {
                        "bibcode": d.get("bibcode"),
                        "title": (d.get("title") or [None])[0],
                    }
                    for d in payload.get("response", {}).get("docs", [])
                ],
            }
        except Exception as exc:  # noqa: BLE001
            rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
        dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print(name, rec.get("numFound"), rec.get("error"), flush=True)


if __name__ == "__main__":
    main()
