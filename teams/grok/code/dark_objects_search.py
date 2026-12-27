"""ADS/arXiv first-wave search for job 31-grok-b-compare-known."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_objects"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def ensure() -> None:
    for name in ("ads", "arxiv", "pages"):
        (CACHE / name).mkdir(parents=True, exist_ok=True)


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,year,author,identifier,abstract,citation_count",
            "rows": rows,
            "start": 0,
            "sort": "citation_count desc",
        }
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
                    "citation_count": d.get("citation_count"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


def arxiv(query: str, name: str, n: int = 8) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": n}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml")
    time.sleep(0.4)


def main() -> None:
    ensure()
    named = [
        ('abs:"Epsilon Aurigae" OR abs:"eps Aur" OR object:"eps Aur"', "eps_aur"),
        ('abs:"EE Cephei" OR abs:"EE Cep" OR object:"EE Cep"', "ee_cep"),
        ('abs:"TYC 2505-672-1" OR abs:"TYC 2505-672"', "tyc2505"),
        ('abs:"KH 15D" OR object:"KH 15D"', "kh15d"),
        ('abs:"OGLE-LMC-ECL-11893" OR abs:"OGLE LMC ECL 11893"', "ogle11893"),
        ('abs:"V383 Sco" OR abs:"V383 Scorpii" OR object:"V383 Sco"', "v383sco"),
        ('abs:"ELHC 10" OR abs:"ELHC10"', "elhc10"),
        ('abs:"Gaia17bpp" OR abs:"Gaia 17bpp"', "gaia17bpp"),
        ('abs:"ASASSN-21co" OR abs:"ASASSN 21co"', "asassn21co"),
    ]
    for q, name in named:
        ads(q, name, rows=12)

    ads(
        'abs:"long" AND (abs:eclipse OR abs:occultation OR abs:dimming) AND (abs:disk OR abs:disc) AND year:2014-2026',
        "long_disc_eclipse",
        rows=25,
    )
    ads(
        '(abs:"ASASSN-24fw" OR abs:"ASASSN-21js" OR abs:"ASASSN-21qj" OR abs:"ASASSN-21co")',
        "asassn_named",
        rows=15,
    )
    ads(
        'year:2024-2026 AND (abs:occultation OR abs:"long eclipse" OR abs:"deep dimming" OR abs:"big dipper") AND (abs:disk OR abs:disc OR abs:ring)',
        "recent_occult",
        rows=25,
    )
    ads(
        'year:2026 AND (abs:"Gaia DR4" OR abs:"Gaia DR3") AND (abs:disk OR abs:disc) AND (abs:eclipse OR abs:dimming OR abs:occult)',
        "gaia_dr4_disc",
        rows=20,
    )
    ads(
        'abs:"1SWASP J1407" OR abs:"J140747" OR abs:"PDS 110" OR abs:"VVV-WIT-08" OR abs:"EPIC 204278916"',
        "other_rings",
        rows=15,
    )
    ads(
        'abs:"big dipper" OR abs:"Big Dippers" AND year:2020-2026',
        "big_dippers",
        rows=15,
    )
    ads(
        'citations(bibcode:2025OJAp....8E.114F)',
        "cite_24fw",
        rows=15,
    )
    ads(
        'citations(bibcode:2026OJAp....956224J)',
        "cite_bigdip",
        rows=15,
    )

    for q, name in [
        ('all:"Epsilon Aurigae" AND all:eclipse', "eps_aur"),
        ('all:"EE Cephei"', "ee_cep"),
        ('all:"TYC 2505-672-1"', "tyc2505"),
        ('all:"KH 15D"', "kh15d"),
        ('all:"OGLE-LMC-ECL-11893"', "ogle11893"),
        ('all:"V383 Sco" OR all:"V383 Scorpii"', "v383sco"),
        ('all:"ELHC 10"', "elhc10"),
        ('all:Gaia17bpp', "gaia17bpp"),
        ('all:"ASASSN-21co"', "asassn21co"),
        ('all:"ASASSN-24fw"', "asassn24fw"),
        ('all:"Gaia DR4" AND all:disk AND all:eclipse', "gaia_dr4_disc"),
    ]:
        arxiv(q, name)


if __name__ == "__main__":
    main()
