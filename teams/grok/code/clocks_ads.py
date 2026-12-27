"""ADS sweep for job 5-clocks-novelty. Token from ADS_TOKEN only; never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "clocks" / "ads"
CACHE.mkdir(parents=True, exist_ok=True)

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub,keyword"
ROWS = 40

QUERIES = [
    'full:"BD+70 1123"',
    'full:"BD+70 1123" OR full:"BD +70 1123" OR full:"BD+70°1123"',
    'full:"TIC 255921197"',
    'full:"255921197"',
    'full:"HD 136709"',
    'full:"TIC 202490797"',
    'full:"202490797"',
    'full:"TIC 377278259"',
    'full:"377278259"',
    'full:"TIC 55746262"',
    'full:"55746262"',
    'full:"4761540214820969216"',
    'full:"BD+70 1123" AND (pulsat OR delta OR "third" OR triple OR companion)',
    'full:"HD 136709" AND (pulsat OR delta OR "third" OR triple OR companion)',
    'full:"TIC 377278259" AND (eclipse OR depth OR shallower OR inclination)',
    'abs:"BD+70 1123"',
    'abs:"HD 136709"',
]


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
                "identifier": doc.get("identifier") or [],
            }
        )
    return {
        "numFound": payload.get("response", {}).get("numFound"),
        "docs": docs,
    }


def safe_name(q: str) -> str:
    keep = []
    for ch in q:
        if ch.isalnum():
            keep.append(ch)
        else:
            keep.append("_")
    return "".join(keep)[:80]


def main() -> None:
    summary = []
    for q in QUERIES:
        payload = ads_query(q)
        slimmed = slim(payload)
        path = CACHE / f"{safe_name(q)}.json"
        path.write_text(json.dumps(slimmed, indent=2), encoding="utf-8")
        titles = [d.get("title") for d in slimmed.get("docs", [])][:8]
        summary.append(
            {
                "q": q,
                "numFound": slimmed.get("numFound"),
                "error": slimmed.get("error"),
                "titles": titles,
            }
        )
        print(slimmed.get("numFound"), q)
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
