"""ADS lookups for remaining named papers."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "ads"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
QUERIES = [
    ("hajdu2022", 'collection:astronomy AND author:Hajdu AND year:2022 AND (abs:OGLE OR abs:eclipse)'),
    ("borkovits2025", 'collection:astronomy AND author:Borkovits AND year:2025 AND (abs:eclipse OR abs:triple OR abs:ETV)'),
    ("zasche", 'collection:astronomy AND author:Zasche AND (abs:"eclipse timing" OR abs:ETV) AND (abs:triple OR abs:third)'),
    ("vizier_hajdu", 'bibcode:2019yCat* AND Hajdu'),
    ("gaia_nss_dr4", 'collection:astronomy AND year:2026 AND title:"Gaia" AND (title:"non-single" OR title:"NSS" OR abs:"nss_two_body")'),
]


def main() -> None:
    for name, q in QUERIES:
        dest = CACHE / f"{name}.json"
        params = urllib.parse.urlencode(
            {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 20}
        )
        req = urllib.request.Request(
            "https://api.adsabs.harvard.edu/v1/search/query?" + params,
            headers={"Authorization": "Bearer " + TOKEN, "User-Agent": "tess-drift-grok/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode())
            rec = {
                "q": q,
                "numFound": payload.get("response", {}).get("numFound"),
                "docs": [
                    {
                        "bibcode": d.get("bibcode"),
                        "title": (d.get("title") or [None])[0],
                        "year": d.get("year"),
                        "identifier": d.get("identifier"),
                    }
                    for d in payload.get("response", {}).get("docs", [])
                ],
            }
        except Exception as exc:  # noqa: BLE001
            rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
        dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print(name, rec.get("numFound"), rec.get("error"), flush=True)
        time.sleep(0.35)


if __name__ == "__main__":
    main()
