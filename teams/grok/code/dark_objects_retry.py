"""Retry failed ADS queries and print short hit lists."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_objects"


def ads(q: str, name: str, rows: int = 12) -> dict:
    token = os.environ.get("ADS_TOKEN", "").strip()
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
    return rec


def show(name: str, n: int = 8) -> None:
    rec = json.loads((CACHE / "ads" / f"{name}.json").read_text(encoding="utf-8"))
    print(f"\n== {name} n={rec.get('numFound')} err={rec.get('error')}")
    for d in (rec.get("docs") or [])[:n]:
        ids = d.get("identifier") or []
        arx = next((x for x in ids if str(x).startswith("arXiv:")), "")
        print(f"  {d.get('year')} {d.get('bibcode')} {arx} | {d.get('title')}")


def arxiv_titles(name: str) -> None:
    path = CACHE / "arxiv" / f"{name}.xml"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith("HTTP") or text.startswith("URLError") or "FAIL" in text[:40]:
        print(f"\n== arxiv {name} FAIL {text[:80]}")
        return
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(text)
    print(f"\n== arxiv {name}")
    for e in root.findall("a:entry", ns)[:8]:
        title = " ".join((e.findtext("a:title", default="", namespaces=ns) or "").split())
        id_ = (e.findtext("a:id", default="", namespaces=ns) or "").rsplit("/", 1)[-1]
        print(f"  {id_} | {title[:110]}")


def main() -> None:
    retries = [
        ('abs:"Epsilon Aurigae"', "eps_aur"),
        ('abs:"EE Cephei" OR abs:"EE Cep"', "ee_cep"),
        ('abs:"KH 15D"', "kh15d"),
        ('abs:"OGLE-LMC-ECL-11893"', "ogle11893"),
        ('abs:"V383 Sco" OR abs:"V383 Scorpii"', "v383sco"),
        ('full:"OGLE-LMC-ECL-11893"', "ogle11893_full"),
        ('full:"V383 Sco"', "v383sco_full"),
        ('full:"ELHC 10" OR full:"ELHC10"', "elhc10_full"),
        ('abs:"ASASSN-24fw"', "asassn24fw"),
        ('abs:"ASASSN-21js"', "asassn21js"),
        ('abs:"Gaia17bpp"', "gaia17bpp_abs"),
        ('year:2023-2026 AND abs:"disk" AND abs:"eclipse" AND (abs:"days" OR abs:"month") AND abs:star', "recent_days"),
    ]
    for q, name in retries:
        ads(q, name)

    for name in [
        "eps_aur",
        "ee_cep",
        "tyc2505",
        "kh15d",
        "ogle11893",
        "ogle11893_full",
        "v383sco",
        "v383sco_full",
        "elhc10",
        "elhc10_full",
        "gaia17bpp",
        "asassn21co",
        "asassn24fw",
        "asassn21js",
        "asassn_named",
        "gaia_dr4_disc",
        "other_rings",
        "big_dippers",
        "cite_24fw",
        "cite_bigdip",
        "recent_occult",
        "recent_days",
        "long_disc_eclipse",
    ]:
        show(name)

    for name in [
        "eps_aur",
        "ee_cep",
        "tyc2505",
        "kh15d",
        "ogle11893",
        "v383sco",
        "elhc10",
        "gaia17bpp",
        "asassn21co",
        "asassn24fw",
        "gaia_dr4_disc",
    ]:
        arxiv_titles(name)


if __name__ == "__main__":
    main()
