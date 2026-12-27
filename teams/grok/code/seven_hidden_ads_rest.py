"""Fetch remaining V1175 ADS rows. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "seven_hidden" / "ads"
token = os.environ.get("ADS_TOKEN", "").strip()
if not token:
    raise SystemExit("ADS_TOKEN is missing")
params = urllib.parse.urlencode(
    {
        "q": 'full:"V1175 Her" OR abs:"V1175 Her"',
        "fl": "bibcode,title,year,author,identifier,abstract",
        "rows": 15,
        "start": 0,
    }
)
req = urllib.request.Request(
    "https://api.adsabs.harvard.edu/v1/search/query?" + params,
    headers={"Authorization": f"Bearer {token}"},
)
with urllib.request.urlopen(req, timeout=45) as resp:
    payload = json.loads(resp.read().decode("utf-8"))
docs = payload.get("response", {}).get("docs", [])
out = []
for d in docs:
    out.append(
        {
            "bibcode": d.get("bibcode"),
            "title": (d.get("title") or [None])[0],
            "year": d.get("year"),
            "identifier": d.get("identifier"),
            "abstract": (d.get("abstract") or "")[:400],
        }
    )
(CACHE / "name_v1175_all.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("N", payload.get("response", {}).get("numFound"), "saved", len(out))
for row in out:
    print(row["year"], row["bibcode"], (row["title"] or "")[:80])
