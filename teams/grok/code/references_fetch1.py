"""First-wave downloads for 74-grok-a-references. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "references"
for sub in ("ads", "arxiv", "zenodo", "journal", "search"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/74 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()

ADS_QUERIES = {
    "Bellm2019": 'title:"Zwicky Transient Facility" author:Bellm year:2019',
    "Borkovits2016": "arXiv:1510.08272",
    "Borkovits2025": "arXiv:2502.09480",
    "Borkovits2026": "arXiv:2604.04004",
    "Claret2021": "arXiv:2107.10765",
    "Conroy2014": "arXiv:1306.0512",
    "Conroy2020": 'title:"Physics of Eclipsing Binaries" author:Conroy year:2020',
    "Czavalinga2023": "arXiv:2212.02903",
    "ElBadry2026": "arXiv:2612.30798",
    "Hajdu2019": "arXiv:1903.00674",
    "Hajdu2022": "arXiv:2110.02391",
    "Huang2020": 'title:"Photometry of 10 Million Stars from the First Two Years of TESS Full Frame Images"',
    "Islam2026": "arXiv:2612.32025",
    "Jiang2026": "arXiv:2608.13269",
    "Kochanek2017": 'title:"The All-Sky Automated Survey for Supernovae (ASAS-SN) Light Curve Server"',
    "Kostov2022": "arXiv:2202.05790",
    "Kostov2024": "arXiv:2309.14200",
    "Mitnyan2024": "arXiv:2402.01486",
    "Mkrtichian2022": 'title:"Pulsating Components of Eclipsing Binaries with Mass Transfer" author:Mkrtichian',
    "Pojmanski2002": 'author:Pojmanski year:2002 title:ASAS',
    "Rappaport2026": "arXiv:2609.25332",
    "Ricker2015": 'title:"Transiting Exoplanet Survey Satellite" author:Ricker year:2015',
    "Shappee2014": 'title:"The Man behind the Curtain: X-rays Drive the UV through NIR Variability in the 2013 AGN Outburst in NGC 2617" author:Shappee',
    "Tang2025": "bibcode:2025NewA..11702357T",
    "Thornton2026": "arXiv:2512.07934",
    "Yang2016": 'author:Yang year:2016 title:V548',
    "Zhu2016": 'author:Zhu year:2016 title:V548',
    "Stasiulis2026": 'author:Stasiulis year:2026',
    "Canli2026": 'author:Canli year:2026',
}

ARXIV_IDS = [
    "1510.08272",
    "2502.09480",
    "2604.04004",
    "2107.10765",
    "1306.0512",
    "2212.02903",
    "2612.30798",
    "1903.00674",
    "2110.02391",
    "2612.32025",
    "2608.13269",
    "2202.05790",
    "2309.14200",
    "2402.01486",
    "2609.25332",
    "2512.07934",
    "1406.0151",  # Bellm ZTF? will confirm from ADS
    "2001.06551",  # Huang QLP? will confirm
    "1402.6983",  # Shappee? will confirm
    "1706.07060",  # Kochanek? will confirm
    "1905.02209",  # Conroy PHOEBE? will confirm
    "1406.0151",
]

# Unique arXiv ids we know from the paper plus likely survey papers.
KNOWN_ARXIV = [
    "1510.08272",
    "2502.09480",
    "2604.04004",
    "2107.10765",
    "1306.0512",
    "2212.02903",
    "2612.30798",
    "1903.00674",
    "2110.02391",
    "2612.32025",
    "2608.13269",
    "2202.05790",
    "2309.14200",
    "2402.01486",
    "2609.25332",
    "2512.07934",
]

ZENODO = {
    "canli_25568330": "https://zenodo.org/api/records/25568330",
    "stasiulis_25590811": "https://zenodo.org/api/records/25590811",
    "canli_html": "https://zenodo.org/records/25568330",
    "stasiulis_html": "https://zenodo.org/records/25590811",
}


def fetch(url: str, dest: Path, headers: dict | None = None, timeout: int = 120) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req_headers = {"User-Agent": UA}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def ads(q: str, dest: Path, rows: int = 8) -> dict:
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,author,year,pub,volume,page,identifier,doi,arxiv_class,abstract",
            "rows": rows,
        }
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def main() -> None:
    log = []
    for key, q in ADS_QUERIES.items():
        log.append({"key": key, **ads(q, CACHE / "ads" / f"{key}.json")})
        time.sleep(0.25)

    for aid in KNOWN_ARXIV:
        log.append(fetch(f"https://arxiv.org/abs/{aid}", CACHE / "arxiv" / f"{aid}_abs.html"))
        time.sleep(0.2)
        log.append(fetch(f"https://arxiv.org/html/{aid}", CACHE / "arxiv" / f"{aid}.html", timeout=180))
        time.sleep(0.2)
        log.append(fetch(f"http://export.arxiv.org/api/query?id_list={aid}", CACHE / "arxiv" / f"{aid}_api.xml"))
        time.sleep(0.2)

    for name, url in ZENODO.items():
        log.append(fetch(url, CACHE / "zenodo" / f"{name}.{'json' if url.endswith(tuple('0123456789')) or '/api/' in url else 'html'}"))
        time.sleep(0.3)

    (CACHE / "fetch1_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"done {ok}/{len(log)}")
    for row in log:
        if not row.get("ok"):
            print("FAIL", row.get("key") or row.get("url"), row.get("error"))


if __name__ == "__main__":
    main()
