"""ADS astronomy-collection searches for remaining names."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "triple_eclipses_known" / "ads"
TOKEN = os.environ["ADS_TOKEN"]
QUERIES = [
    ("astro_dm_sge", 'collection:astronomy AND full:"DM Sge"'),
    ("astro_kic5039441", 'collection:astronomy AND full:"KIC 5039441"'),
    ("astro_koi6125", 'collection:astronomy AND full:"KOI-6125"'),
    ("astro_nsvs8133638", 'collection:astronomy AND full:"NSVS 8133638"'),
    ("astro_nsvs2729390", 'collection:astronomy AND full:"NSVS 2729390"'),
    ("astro_asas112807", 'collection:astronomy AND full:"ASAS J112807-3454.8"'),
    ("astro_gds0848", 'collection:astronomy AND full:"GDS_J0848242-472308"'),
    ("astro_tyc1603", 'collection:astronomy AND (full:"TYC 1603-363-1" OR full:"TYC 1603-00363-1")'),
    ("astro_tyc3851", 'collection:astronomy AND (full:"TYC 3851-946-1" OR full:"TYC 3851-00946-1")'),
    (
        "astro_wuma_te",
        'collection:astronomy AND year:2020-2026 AND (abs:"triply eclipsing" OR abs:"third-body eclipse") AND (abs:"W UMa" OR abs:overcontact OR abs:contact)',
    ),
]


def main() -> None:
    for name, q in QUERIES:
        params = urllib.parse.urlencode(
            {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 15}
        )
        req = urllib.request.Request(
            "https://api.adsabs.harvard.edu/v1/search/query?" + params,
            headers={"Authorization": "Bearer " + TOKEN},
        )
        dest = CACHE / f"{name}.json"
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
                        "year": d.get("year"),
                        "author": (d.get("author") or [None])[0],
                        "identifier": d.get("identifier"),
                        "abstract": d.get("abstract"),
                    }
                    for d in payload.get("response", {}).get("docs", [])
                ],
            }
        except Exception as exc:  # noqa: BLE001
            rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
        dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print(name, rec.get("numFound"), rec.get("error"), flush=True)
        for doc in rec.get("docs") or []:
            print(" ", doc.get("year"), doc.get("bibcode"), doc.get("title"), flush=True)


if __name__ == "__main__":
    main()
