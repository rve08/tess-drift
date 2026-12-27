"""ADS sweep for job 4-laps-novelty. Token from ADS_TOKEN only; never printed."""
from __future__ import annotations

import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "ads"
CACHE.mkdir(parents=True, exist_ok=True)
CSV_PATH = Path(__file__).resolve().parents[3] / "teams" / "claude" / "shared" / "quad_laps.csv"

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub,keyword"
ROWS = 30

EXTRA = [
    'full:"BU CMi"',
    'full:"433545934"',
    'full:"TIC 433545934"',
    'abs:"doubly eclipsing" AND (TESS OR quadruple OR "2+2")',
    'full:"Kostov" AND (quadruple OR "doubly eclipsing") AND (TESS)',
    'full:"outer period" AND TESS AND (quadruple OR "doubly eclipsing")',
    'full:"P_out" AND TESS AND quadruple',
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
    return "".join(keep)[:90]


def stars() -> list[dict]:
    rows = []
    seen = set()
    with CSV_PATH.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            tic = row["tic"]
            if tic in seen:
                continue
            seen.add(tic)
            rows.append(row)
    return rows


def main() -> None:
    summary = {}
    queries: list[tuple[str, str]] = []
    for row in stars():
        tic = row["tic"]
        gaia = row["gaia_dr4"]
        empty = not (row.get("published_outer_period_d") or "").strip()
        tag = "empty" if empty else "listed"
        queries.append((f"{tic}_{tag}", f'full:"TIC {tic}"'))
        queries.append((f"{tic}_{tag}", f'full:"{tic}"'))
        queries.append((f"{tic}_{tag}", f'full:"{gaia}"'))
        queries.append(
            (
                f"{tic}_{tag}",
                f'full:"{tic}" AND (quadruple OR "outer period" OR "third" OR LTTE OR "2+2" OR "doubly eclipsing")',
            )
        )
    for q in EXTRA:
        queries.append(("extra", q))

    for star, q in queries:
        payload = slim(ads_query(q))
        dest = CACHE / f"{star}__{safe_name(q)}.json"
        dest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        n = payload.get("numFound")
        err = payload.get("error")
        titles = []
        for doc in payload.get("docs") or []:
            titles.append(f"{doc.get('year')} {doc.get('bibcode')} {doc.get('title')}")
        summary.setdefault(star, []).append(
            {"q": q, "numFound": n, "error": err, "titles": titles[:12]}
        )
        print(f"{star}\t{n}\t{err}\t{q}")
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
