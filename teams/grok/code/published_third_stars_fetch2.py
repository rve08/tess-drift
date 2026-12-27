"""Download remaining prior-check records and paper pages for 59-grok-b."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars"
for sub in ("arxiv", "vizier", "pages", "zenodo", "ads"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok/1.0"}
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
CDS = "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"


def fetch(url: str, dest: Path, timeout: int = 60) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def vizier(source: str, name: str, extra: str = "-out.max=5000") -> None:
    dest = CACHE / "vizier" / f"{name}.tsv"
    url = f"{CDS}?-source={source}&{extra}"
    fetch(url, dest, timeout=90)


def ads(name: str, q: str) -> None:
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 20}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": "Bearer " + TOKEN, "User-Agent": "tess-drift-grok/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode())
        rec = {
            "q": q,
            "numFound": payload.get("response", {}).get("numFound"),
            "docs": [
                {
                    "bibcode": d.get("bibcode"),
                    "title": (d.get("title") or [None])[0],
                    "year": d.get("year"),
                    "identifier": d.get("identifier"),
                    "abstract": d.get("abstract"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def main() -> None:
    ads("badul", 'collection:astronomy AND (author:Badul OR abs:"Eclipse-timing confirmation of Gaia DR4")')
    ads("taubenheim", 'collection:astronomy AND (author:Taubenheim OR abs:"13 New Candidate Compact Triples")')
    ads("doos", 'collection:astronomy AND author:Doos AND year:2026')
    ads("ycat_hajdu2022", 'bibcode:2022yCat* AND Hajdu')
    ads("ycat_mitnyan", 'bibcode:2024yCat* AND Mitnyan')
    ads("ycat_borkovits2025", 'bibcode:2025yCat* AND Borkovits')
    ads("ycat_hajdu2019", 'title:"Eclipse timing variation" AND Hajdu AND yCat')

    fetch("https://zenodo.org/api/records/24946743", CACHE / "zenodo" / "24946743.json")
    fetch("https://zenodo.org/records/24946743", CACHE / "pages" / "zenodo_24946743.html")
    fetch(
        "https://zenodo.org/api/records/24817706/files/README.md/content",
        CACHE / "zenodo" / "24817706_README.md",
    )
    fetch(
        "https://zenodo.org/api/records/24817706/files/gaia_dr4_etv_triples_19systems.csv/content",
        CACHE / "zenodo" / "24817706_19systems.csv",
    )
    fetch(
        "https://zenodo.org/api/records?q=Taubenheim&size=10",
        CACHE / "zenodo" / "taubenheim_search.json",
    )
    fetch(
        "https://zenodo.org/api/records?q=Badul%20Gaia%20DR4&size=10",
        CACHE / "zenodo" / "badul_search.json",
    )

    papers = [
        ("1510.08272", "borkovits2016"),
        ("1306.0512", "conroy2014"),
        ("1903.00674", "hajdu2019"),
        ("2110.02391", "hajdu2022"),
        ("2402.01486", "mitnyan2024"),
        ("2502.09480", "borkovits2025"),
        ("2510.04565", "borkovits2025b"),
        ("2403.16657", "zasche2024"),
        ("2012.03614", "zasche2020"),
        ("2205.03934", "zasche2022"),
        ("2609.25332", "zasche2026a"),
    ]
    for arxiv_id, name in papers:
        fetch(f"https://arxiv.org/html/{arxiv_id}", CACHE / "arxiv" / f"{name}.html")
        fetch(f"https://arxiv.org/pdf/{arxiv_id}", CACHE / "arxiv" / f"{name}.pdf")
        time.sleep(0.4)

    vizier("J/MNRAS/455/4136", "cds_borkovits2016_index")
    vizier("J/AJ/147/45", "cds_conroy2014_index")
    vizier("J/MNRAS/485/2562", "cds_hajdu2019_index")
    vizier("J/A+A/685/A43", "cds_mitnyan2024_index")
    vizier("J/A+A/695/A209", "cds_borkovits2025_index")
    vizier("J/A+A/703/A153", "cds_borkovits2025b_index")
    vizier("J/MNRAS/509/246", "cds_hajdu2022_index")
    print("DONE fetch2", flush=True)


if __name__ == "__main__":
    main()
