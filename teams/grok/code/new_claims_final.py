"""Final lookups for 13-novelty-new-claims. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier", "rows": 10, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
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
                "identifier": d.get("identifier"),
            }
            for d in payload.get("response", {}).get("docs", [])
        ],
    }
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec["numFound"])
    for d in rec["docs"][:8]:
        title = d["title"] or ""
        print(" ", d["year"], d["bibcode"], title[:90])


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def main() -> None:
    ads("bibcode:2025AJ....170..331B", "baum2025")
    ads('full:"ZTF J205454.48+395055.3"', "name_195b")
    ads('author:Zasche AND abs:TESS AND year:2023-2026', "zasche_later")
    ads('full:"QLP" AND full:"timestamp" AND full:"Sector 15"', "qlp_s15_ts")
    ads('full:"QLP" AND full:"barycentric timing correction"', "qlp_btc")
    fetch(
        "https://content.cld.iop.org/journals/1538-3881/171/1/29/revision1/ajae1b8at2_mrt.txt",
        CACHE / "pages" / "kostov2026_t2_mrt.txt",
    )
    fetch(
        "https://content.cld.iop.org/journals/1538-3881/171/1/29/revision1/ajae1b8at1_mrt.txt",
        CACHE / "pages" / "kostov2026_t1_mrt.txt",
    )
    fetch(
        "https://arxiv.org/html/2209.10384",
        CACHE / "pages" / "southworth2022.html",
    )


if __name__ == "__main__":
    main()
