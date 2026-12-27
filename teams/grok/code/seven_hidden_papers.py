"""Open V1175 Her papers and remaining name searches. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def ads(q: str, name: str, rows: int = 15) -> None:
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


def fetch(url: str, dest: Path, timeout: int = 50) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def grep(path: Path, needles: list[str]) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in needles if n in text]
    print("GREP", path.name, ",".join(hits) if hits else "none", path.stat().st_size, flush=True)


def main() -> None:
    print("start papers", flush=True)
    pages = [
        ("https://arxiv.org/html/2308.11345", "joshi2024.html"),
        ("https://ar5iv.labs.arxiv.org/html/2308.11345", "joshi2024_ar5iv.html"),
        ("https://arxiv.org/pdf/2308.11345", "joshi2024.pdf"),
        ("https://arxiv.org/html/1806.11220", "lu2018.html"),
        ("https://arxiv.org/abs/1806.11220", "lu2018_abs.html"),
        ("https://iopscience.iop.org/article/10.3847/1538-3881/aad001", "lu2018_iop.html"),
        ("https://iopscience.iop.org/article/10.1088/1674-4527/acc2a0", "chang2023_iop.html"),
        ("https://iopscience.iop.org/article/10.1088/1674-4527/acc2a0/pdf", "chang2023.pdf"),
        ("https://arxiv.org/search/?query=V1175+Her&searchtype=all", "arxiv_v1175.html"),
        ("https://export.arxiv.org/api/query?search_query=all:%22V1175+Her%22&start=0&max_results=10", "arxiv_v1175.xml"),
        ("https://export.arxiv.org/api/query?search_query=all:%22V1069+Per%22&start=0&max_results=5", "arxiv_v1069.xml"),
        ("https://export.arxiv.org/api/query?search_query=all:%22NN+Lyn%22&start=0&max_results=5", "arxiv_nnlyn.xml"),
        ("https://ui.adsabs.harvard.edu/abs/2023RAA....23d5017C/abstract", "chang2023_ads.html"),
        ("https://articles.adsabs.harvard.edu/pdf/2015CoSka..45...28K", "kjurkchieva2015b.pdf"),
    ]
    needles = [
        "V1175",
        "258090106",
        "1298281378502055296",
        "third",
        "7.5",
        "NSVS 1776195",
        "V1069",
        "NN Lyn",
        "241124870",
        "39718089",
    ]
    for url, name in pages:
        dest = CACHE / "pages" / name
        fetch(url, dest)
        if dest.suffix in {".html", ".xml", ".txt"} and dest.stat().st_size > 200:
            grep(dest, needles)

    ads('bibcode:2023RAA....23d5017C', "bib_chang2023")
    ads('bibcode:2018AJ....156...88L', "bib_lu2018")
    ads('full:"V1069 Per" OR abs:"V1069 Per" OR full:"V1069 Persei"', "name_v1069b")
    ads('full:"NN Lyncis" OR abs:"NN Lyncis"', "name_nnlync")
    ads('full:"NSVS 1776195"', "name_nsvs_full")
    ads('abs:"HH UMa" AND abs:"V1175 Her"', "chang_abs")
    print("done papers", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
