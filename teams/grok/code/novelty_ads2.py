"""Extra ADS queries for remaining names and Gaia IDs. Token from environment only."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty" / "ads2"
CACHE.mkdir(parents=True, exist_ok=True)

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub"
ROWS = 30

QUERIES = [
    'full:"HD 189371"',
    'full:"BD+54 2255"',
    'full:"2137780359106512640"',
    'full:"4765834696783378816"',
    'full:"1429924904966731392"',
    'full:"4761540210523636608"',
    'full:"2130107726449834496"',
    'full:"1121970222221461120"',
    'full:"542114173716096000"',
    'full:"5265856885329446400"',
    'full:"5482799600458794624"',
    'full:"4658630187093313664"',
    'full:"4642053155197039104"',
    'full:"TYC 9155-22-1"',
    'full:"SAO 6642"',
    'full:"TYC 4378-746-1"',
    'full:"HU 1395"',
    'full:"ASAS J055010-5648.4"',
    'full:"055010-5648"',
    'full:"WISE J163047.5+545403"',
    'full:"WISE J065712.7-661648"',
    'full:"AK Dra" AND (O-C OR "O-C" OR minima OR eclipse)',
    'full:"TY UMi" AND (O-C OR "O-C" OR minima OR eclipse)',
    'full:"KIC 12013550"',
    'full:"TIC 32000625"',
    'full:"32000625"',
    'abs:"V548 Cyg" AND (pulsat OR "third" OR companion)',
    'full:"TIC 260502102"',
    'full:"TIC 280321964"',
    'full:"TIC 358018610"',
    'full:"TIC 377278259"',
    'full:"TIC 177118376"',
    'full:"TIC 298264838"',
    'full:"TIC 350622185"',
    'full:"TIC 55746262"',
]


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def ads_query(q: str) -> dict:
    params = urllib.parse.urlencode(
        {"q": q, "fl": FL, "rows": ROWS, "start": 0, "sort": "date desc"}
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
                "doi": (doc.get("doi") or [None])[0],
                "pub": doc.get("pub"),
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
    summary = []
    for q in QUERIES:
        payload = slim(ads_query(q))
        dest = CACHE / f"{safe_name(q)}.json"
        dest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        titles = []
        for doc in payload.get("docs") or []:
            titles.append(f"{doc.get('year')} {doc.get('bibcode')} {doc.get('title')}")
        summary.append(
            {
                "q": q,
                "numFound": payload.get("numFound"),
                "error": payload.get("error"),
                "titles": titles[:12],
            }
        )
        print(f"{payload.get('numFound')}\t{payload.get('error')}\t{q}")
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
