"""Open papers named by ADS for long-eclipse stars. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses"
UA = {"User-Agent": "tess-drift-grok/1.0"}
PAGES = CACHE / "pages"
PAGES.mkdir(parents=True, exist_ok=True)


def fetch(url: str, dest: Path, timeout: int = 45) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print(dest.name, "ok", dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(dest.name, type(exc).__name__, str(exc)[:80], flush=True)


def ads_one(token: str, q: str, dest: Path) -> None:
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,abstract,identifier", "rows": 8, "start": 0}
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
                    "abstract": d.get("abstract"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
        dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print("ADS", q, rec["numFound"], flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(json.dumps({"q": q, "error": type(exc).__name__ + ": " + str(exc)}), encoding="utf-8")
        print("ADS", q, type(exc).__name__, flush=True)


def main() -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    urls = {
        "frandsen2013_ads.html": "https://ui.adsabs.harvard.edu/abs/2013A%26A...556A.138F/abstract",
        "frandsen2013_eprint.html": "https://ui.adsabs.harvard.edu/link_gateway/2013A%26A...556A.138F/EPRINT_HTML",
        "frandsen2013_article.html": "https://ui.adsabs.harvard.edu/link_gateway/2013A%26A...556A.138F/ARTICLE",
        "v1177_ads.html": "https://ui.adsabs.harvard.edu/abs/2024BAAVC.201...36L/abstract",
        "v1177_article.html": "https://ui.adsabs.harvard.edu/link_gateway/2024BAAVC.201...36L/ARTICLE",
        "nsv2975_ads.html": "https://ui.adsabs.harvard.edu/abs/1990PTarO..53..170O/abstract",
        "nsv2975_article.html": "https://ui.adsabs.harvard.edu/link_gateway/1990PTarO..53..170O/ARTICLE",
        "kic8410637_arxiv_search.html": "https://arxiv.org/search/?query=KIC+8410637&searchtype=all",
        "v1177_arxiv_search.html": "https://arxiv.org/search/?query=V1177+Cas&searchtype=all",
        "hd137867_arxiv_search.html": "https://arxiv.org/search/?query=HD+137867&searchtype=all",
        "hd4292_arxiv_search.html": "https://arxiv.org/search/?query=HD+4292&searchtype=all",
        "hd46246_arxiv_search.html": "https://arxiv.org/search/?query=HD+46246&searchtype=all",
        "nsv2975_arxiv_search.html": "https://arxiv.org/search/?query=NSV+2975&searchtype=all",
    }
    for name, url in urls.items():
        fetch(url, PAGES / name)
    if token:
        for q, fname in (
            ('abs:"HD137867" OR title:"HD137867" OR identifier:"HD137867" OR full:"HD137867"', "ads_hd137867.json"),
            ('abs:"HD4292" OR title:"HD4292" OR identifier:"HD 4292" OR full:"HD4292"', "ads_hd4292.json"),
            ('abs:"HD46246" OR title:"HD46246" OR identifier:"HD46246" OR full:"HD46246"', "ads_hd46246.json"),
            ('abs:"HD 354773" OR title:"HD 354773" OR identifier:"HD 354773" OR full:"HD354773"', "ads_hd354773.json"),
            ("V1177 Cas", "ads_v1177_plain.json"),
            ("NSV 2975", "ads_nsv2975_plain.json"),
            ("KIC 8410637 period", "ads_kic8410637_period.json"),
        ):
            ads_one(token, q, CACHE / "ads" / fname)


if __name__ == "__main__":
    main()
