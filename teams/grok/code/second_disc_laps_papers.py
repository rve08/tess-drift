"""Open remaining named papers for 19-grok-a4."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "second_disc_laps"
UA = {"User-Agent": "tess-drift-grok/1.0"}
NEEDLES = [
    "458740670",
    "271186951",
    "414475823",
    "466187603",
    "29046597",
    "10431395",
    "08492539",
    "14565068",
    "11010515",
    "08503096",
]


def ads(q: str, name: str, rows: int = 10) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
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
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def grep(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, ",".join(hits) if hits else "none", path.stat().st_size, flush=True)


def main() -> None:
    print("start a4 papers", flush=True)
    pages = [
        ("https://arxiv.org/html/2510.27470", "pages/kostov2026.html"),
        ("https://arxiv.org/html/2312.08529", "pages/vaessen2024.html"),
        ("https://arxiv.org/html/2306.10849", "pages/zasche2023seven.html"),
        ("https://arxiv.org/html/2203.05098", "pages/zasche2022four.html"),
        ("https://arxiv.org/html/2504.17298", "pages/zasche2025three.html"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/682/A164&-out.max=unlimited", "vizier/vaessen2024.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/664/A96/table2&-out.max=unlimited", "vizier/zasche2022_t2.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/675/A113&-out.max=unlimited", "vizier/zasche2023seven.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/539/1015&-out.max=unlimited", "vizier/zasche2025three.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/153/dr5&-c=9.490718%2060.373201&-c.rs=30&-out.max=20", "vizier/lamost_v153.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/164&-c=9.490718%2060.373201&-c.rs=30&-out.max=20", "vizier/lamost_v164.tsv"),
    ]
    for url, rel in pages:
        dest = CACHE / rel
        fetch(url, dest)
        if dest.exists() and dest.stat().st_size > 200:
            grep(dest)
    ads('year:2022-2026 AND abs:quadruple AND (author:"Adam" OR author:"Ádám" OR author:"Adam,") AND (abs:TESS OR abs:"2+2")', "adam_quad3")
    print("done a4 papers", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
