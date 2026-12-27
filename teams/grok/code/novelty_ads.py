"""ADS literature sweep for job 3-novelty-sweep. Reads ADS_TOKEN from the environment.
Never prints, logs, or writes the token.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty" / "ads"
CACHE.mkdir(parents=True, exist_ok=True)

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub,keyword"
ROWS = 40

QUERIES = {
    "V548Cyg": [
        'full:"V548 Cyg"',
        'full:"V548 Cygni"',
        'full:"V548 Cyg" AND (triple OR tertiary OR "third body" OR "third star" OR LTTE OR "light-time" OR "light time" OR quadruple)',
        'full:"V548 Cyg" AND (pulsat OR "delta Scuti" OR DSCT OR oEA)',
        'full:"165310952"',
        'abs:"V548 Cyg"',
        'title:"V548 Cyg"',
    ],
    "358018610": [
        'full:"358018610"',
        'full:"TIC 358018610"',
        'full:"1149198218934709632"',
    ],
    "350622185": [
        'full:"350622185"',
        'full:"TIC 350622185"',
        'full:"ASAS J055010-5648.4"',
        'full:"055010-5648.4"',
        'full:"HU 1395"',
    ],
    "298264838": [
        'full:"298264838"',
        'full:"TIC 298264838"',
        'full:"WISE J163047.5+545403"',
        'full:"163047.5+545403"',
    ],
    "177118376": [
        'full:"177118376"',
        'full:"TIC 177118376"',
        'full:"WISE J065712.7-661648"',
        'full:"065712.7-661648"',
    ],
    "55746262n": [
        'full:"4761540214820969216"',
        'full:"55746262"',
        'full:"TIC 55746262"',
    ],
    "26542657": [
        'full:"26542657"',
        'full:"TIC 26542657"',
        'full:"KIC 12013550"',
        'full:"12013550"',
        'full:"KIC 12013550" AND (triple OR tertiary OR LTTE OR "third")',
    ],
    "102929927": [
        'full:"102929927"',
        'full:"TIC 102929927"',
        'full:"BD+71 475"',
        'full:"BD +71 475"',
        'full:"BD+71  475"',
    ],
    "280321964": [
        'full:"280321964"',
        'full:"TIC 280321964"',
    ],
    "141685465": [
        'full:"141685465"',
        'full:"TIC 141685465"',
    ],
    "260502102": [
        'full:"260502102"',
        'full:"TIC 260502102"',
    ],
    "373915220": [
        'full:"373915220"',
        'full:"TIC 373915220"',
    ],
    "32000625": [
        'full:"TIC 32000625"',
        'full:"32000625" AND (triple OR tertiary OR "third body" OR LTTE OR orbit)',
    ],
    "377278259": [
        'full:"377278259"',
        'full:"TIC 377278259"',
        'full:"2213047255786256000"',
    ],
    "AKDra": [
        'full:"AK Dra"',
        'full:"AK Draconis"',
        'full:"AK Dra" AND (triple OR tertiary OR "third body" OR LTTE OR "light-time" OR period)',
        'full:"289722957"',
        'title:"AK Dra"',
    ],
    "TYUMi": [
        'full:"TY UMi"',
        'full:"TY Ursae Minoris"',
        'full:"TY UMi" AND (triple OR tertiary OR "third body" OR LTTE OR "light-time" OR period)',
        'full:"159298033"',
        'title:"TY UMi"',
    ],
    "controls": [
        'bibcode:2016AJ....151..107Z',
        'bibcode:2022Galax..10...97M',
        'bibcode:2016AJ....152...49Y',
        'full:"V548 Cyg" AND full:"5.5"',
    ],
}


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def ads_query(q: str, rows: int = ROWS) -> dict:
    params = urllib.parse.urlencode(
        {"q": q, "fl": FL, "rows": rows, "start": 0, "sort": "date desc"}
    )
    req = urllib.request.Request(
        f"{API}?{params}",
        headers={"Authorization": f"Bearer {token()}"},
    )
    last_err = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            time.sleep(0.22)
            return payload
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            body = exc.read().decode("utf-8", errors="replace")[:400]
            return {"error": last_err, "body": body, "q": q}
        except Exception as exc:  # noqa: BLE001
            last_err = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    return {"error": last_err, "q": q}


def slim(payload: dict) -> dict:
    if "error" in payload:
        return payload
    docs = []
    for doc in payload.get("response", {}).get("docs", []):
        docs.append(
            {
                "bibcode": doc.get("bibcode"),
                "title": (doc.get("title") or [None])[0],
                "year": doc.get("year"),
                "author": (doc.get("author") or [])[:8],
                "citation_count": doc.get("citation_count"),
                "doi": (doc.get("doi") or [None])[0],
                "pub": doc.get("pub"),
                "identifier": doc.get("identifier") or [],
                "abstract": doc.get("abstract"),
            }
        )
    return {
        "q": payload.get("responseHeader", {}).get("params", {}).get("q"),
        "numFound": payload.get("response", {}).get("numFound"),
        "docs": docs,
    }


def safe_name(text: str) -> str:
    keep = []
    for ch in text:
        if ch.isalnum() or ch in "-_.":
            keep.append(ch)
        else:
            keep.append("_")
    return "".join(keep)[:80]


def main() -> None:
    summary = {}
    for star, queries in QUERIES.items():
        summary[star] = []
        for q in queries:
            payload = slim(ads_query(q))
            dest = CACHE / f"{star}__{safe_name(q)}.json"
            dest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            n = payload.get("numFound")
            err = payload.get("error")
            titles = []
            for doc in payload.get("docs") or []:
                titles.append(f"{doc.get('year')} {doc.get('bibcode')} {doc.get('title')}")
            summary[star].append({"q": q, "numFound": n, "error": err, "titles": titles[:12]})
            print(f"{star}\t{n}\t{err}\t{q}")
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
