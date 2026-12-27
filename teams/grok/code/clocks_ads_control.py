"""ADS control query. Token from ADS_TOKEN only; never printed."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "clocks" / "ads2"
CACHE.mkdir(parents=True, exist_ok=True)


def main() -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    queries = [
        'title:"Detection of delta Scuti Pulsators in the Eclipsing Binaries Observed by TESS"',
        "full:255921197",
        "abs:255921197",
        "full:202490797",
    ]
    out = []
    for q in queries:
        params = urllib.parse.urlencode(
            {"q": q, "fl": "bibcode,title,year", "rows": 5, "start": 0}
        )
        req = urllib.request.Request(
            "https://api.adsabs.harvard.edu/v1/search/query?" + params,
            headers={"Authorization": f"Bearer {token}"},
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        docs = [
            {
                "bibcode": d.get("bibcode"),
                "title": (d.get("title") or [None])[0],
                "year": d.get("year"),
            }
            for d in payload.get("response", {}).get("docs", [])
        ]
        rec = {"q": q, "numFound": payload.get("response", {}).get("numFound"), "docs": docs}
        out.append(rec)
        print(rec["numFound"], q)
    (CACHE / "control.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
