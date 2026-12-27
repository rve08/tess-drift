"""Last-wave name, catalogue, and method lookups for 19-grok-a-novelty-four."""
from __future__ import annotations

import csv
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_four"
UNZIP = CACHE / "zenodo" / "unzipped" / "74_star_pairs_changing_eclipses"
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
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 80) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def list_zenodo_stars() -> None:
    rows = []
    for fname in ("table1_changing_pairs.csv", "table2_probable_pairs.csv"):
        with (UNZIP / fname).open(encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                rows.append(
                    {
                        "table": fname,
                        "number": rec.get("number"),
                        "gaia_dr4_id": rec.get("gaia_dr4_id"),
                        "tic": rec.get("tic"),
                        "name": rec.get("name"),
                        "period_d": rec.get("period_d"),
                        "change": rec.get("change"),
                    }
                )
    out = CACHE / "zenodo" / "star_list.json"
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    tics = {r["tic"] for r in rows if r["tic"]}
    gaia = {r["gaia_dr4_id"] for r in rows}
    five_tic = {"125787704", "412074304", "59453672", "370440624", "414026507"}
    five_gaia = {
        "5612234697703939200",
        "6060833930032002176",
        "3363552132614602880",
        "5243829651635260544",
        "2007566227834657280",
    }
    print("ZENODO_N", len(rows), "TIC_MATCH", sorted(tics & five_tic), "GAIA_MATCH", sorted(gaia & five_gaia))


def main() -> None:
    list_zenodo_stars()
    ads('full:"HD 197102" OR abs:"HD 197102"', "hd197102")
    ads('full:"V400 Vul" OR full:"V0400 Vul" OR abs:"V400 Vul"', "v400vul")
    ads('full:"V400 Vulpeculae"', "v400vulpec")
    ads('full:"BEST F2_27629" OR full:"F2_27629"', "best249")
    ads('full:"ASASSN-V J023347.95+533208.0" OR full:"ASASSN-V J204042.29+260446.2"', "asassn_names")
    ads(
        'full:"Gaia" AND full:"eclipsing" AND (full:"photocentric" OR full:"photocentre" OR full:"photocenter") AND (full:orientation OR full:"position angle" OR full:"sky orientation" OR full:node)',
        "method_photocentric",
    )
    ads(
        'abs:"Gaia DR4" AND abs:astrometr* AND abs:eclipsing AND (abs:orientation OR abs:"position angle" OR abs:node)',
        "method_dr4_orient",
    )
    ads(
        'full:"single" AND full:"Gaia" AND full:"eclipse" AND full:"astrometr" AND full:"binary"',
        "method_single",
    )
    ads('title:"V400 Vul" OR title:"V0400 Vul" OR title:"HD 197102"', "title_v400")
    ads('full:"197102" AND (full:HD OR full:star OR full:Vul)', "hd197102_num")

    fetch(
        "https://asas-sn.osu.edu/variables/e650dad6-a622-5bd9-8dbd-4389ea81e117",
        CACHE / "pages" / "asassn_detail_249.html",
    )
    fetch(
        "https://asas-sn.osu.edu/variables/7cb7d969-9e14-5a6a-b037-9ba3d0c1a7e7",
        CACHE / "pages" / "asassn_detail_291.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=V0400%20Vul&-out.max=5",
        CACHE / "vizier" / "gcvs_v400vul.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=III/135A&HD=197102&-out.max=3",
        CACHE / "vizier" / "hd_197102.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=V0400%20Vul&-out.max=5",
        CACHE / "vizier" / "vsx_v400.tsv",
    )
    fetch(
        "http://export.arxiv.org/api/query?search_query=all:%22HD+197102%22&start=0&max_results=8",
        CACHE / "arxiv" / "hd197102.xml",
    )
    fetch(
        "http://export.arxiv.org/api/query?search_query=all:%22V400+Vul%22&start=0&max_results=8",
        CACHE / "arxiv" / "v400vul.xml",
    )
    fetch(
        "https://arxiv.org/html/2309.01639",
        CACHE / "pages" / "czavalinga2023.html",
    )
    fetch(
        "https://ar5iv.labs.arxiv.org/html/2309.01639",
        CACHE / "pages" / "czavalinga2023_ar5iv.html",
    )


if __name__ == "__main__":
    main()
