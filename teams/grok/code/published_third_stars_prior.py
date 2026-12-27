"""Search whether Gaia DR4 already checked published ET third-star laps."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars"
for sub in ("ads", "arxiv", "zenodo", "pages"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TOKEN = os.environ.get("ADS_TOKEN", "").strip()
UA = {"User-Agent": "tess-drift-grok/1.0"}

ADS = [
    (
        "dr4_etv",
        'collection:astronomy AND year:2026 AND (abs:"Gaia DR4" OR abs:"Gaia Data Release 4") AND (abs:"eclipse timing" OR abs:ETV OR abs:"eclipse-timing") AND (abs:tertiary OR abs:"third star" OR abs:"third body" OR abs:triple)',
    ),
    (
        "dr4_published",
        'collection:astronomy AND year:2026 AND abs:"Gaia DR4" AND (abs:"published" OR abs:confirm OR abs:confirmed) AND (abs:"eclipse timing" OR abs:ETV)',
    ),
    (
        "islam",
        'collection:astronomy AND (arXiv:2612.32025 OR title:"Edge-on outer orbits of Gaia DR4")',
    ),
    (
        "borkovits2016",
        'collection:astronomy AND (title:"Kepler" AND author:Borkovits AND year:2016 AND (abs:triple OR abs:tertiary OR abs:ETV))',
    ),
    (
        "hajdu2019",
        'collection:astronomy AND author:Hajdu AND year:2019 AND (abs:OGLE OR abs:eclipse)',
    ),
    (
        "mitnyan2024",
        'collection:astronomy AND author:Mitnyan AND year:2024',
    ),
    (
        "conroy2014",
        'collection:astronomy AND author:Conroy AND year:2014 AND (abs:Kepler OR abs:eclipse)',
    ),
]

ARXIV = [
    ("islam", "all:2612.32025"),
    ("dr4_etv", 'all:"Gaia DR4" AND all:"eclipse timing"'),
    ("openorbit", "all:2612.30798"),
]


def ads(q: str, name: str) -> None:
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 20}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": "Bearer " + TOKEN, **UA},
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
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    if not TOKEN:
        raise SystemExit("ADS_TOKEN is missing")
    for name, q in ADS:
        ads(q, name)
    for name, q in ARXIV:
        fetch(
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": 15}),
            CACHE / "arxiv" / f"{name}.xml",
        )
        time.sleep(3)
    fetch(
        "https://zenodo.org/api/records?"
        + urllib.parse.urlencode({"q": '"Gaia DR4" "eclipse timing"', "size": 10}),
        CACHE / "zenodo" / "dr4_etv.json",
    )
    print("DONE prior", flush=True)


if __name__ == "__main__":
    main()
