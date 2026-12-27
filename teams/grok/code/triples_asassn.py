"""ASAS-SN, HD, GCVS, ADS leftover lookups for 9-novelty-triples."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triples"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author", "rows": 12, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def main() -> None:
    pages = {
        "asassn_155c.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=346.04016+42.18781&-c.rs=30&-out.max=5",
        "asassn_445c.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=36.22455+58.15429&-c.rs=30&-out.max=5",
        "asassn_278c.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=307.50365+48.60708&-c.rs=30&-out.max=5",
        "asassn_bvc.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=119.68821+5.62326&-c.rs=30&-out.max=5",
        "hd_65396.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=III/135A/catalog&HD=65396&-out=HD,DM,SpType&-out.max=3",
        "gcvs_bvcmi.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=BV%20CMi&-out.max=3",
        "gcvs_v761.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=V0761%20Per&-out.max=3",
        "gcvs_v498.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=V0498%20Cyg&-out.max=3",
        "zakirov_vizier.html": "https://vizier.idia.ac.za/viz-bin/VizieR?-source=J/other/KFNT/25.115",
        "arxiv_rappaport9.html": "https://ar5iv.labs.arxiv.org/html/2301.13810",
        "ibvs4659.pdf": "https://www.konkoly.hu/pub/ibvs/4601/4659.pdf",
    }
    for name, url in pages.items():
        fetch(url, CACHE / "pages" / name)
        time.sleep(0.5)

    ads('abs:"V761 Per"', "abs_v761")
    ads('abs:"V0761 Per"', "abs_v0761")
    ads('abs:"V498 Cyg"', "abs_v498")
    ads('abs:"BV CMi"', "abs_bvcmi_retry")
    ads('full:"HD 65396"', "full_hd65396")
    ads('full:"HIP 38987"', "full_hip38987_retry")
    ads('title:"V498 Cygni"', "title_v498ni2")
    ads("arXiv:2301.13810", "arxiv_rapp9")
    ads("arXiv:2309.01639", "arxiv_cza4b")
    ads('full:"NSVS 6143186"', "full_nsvs_retry")


if __name__ == "__main__":
    main()
