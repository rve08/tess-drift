"""Last novelty lookups for TIC 135917659: VSX page, catalogue rows, citing papers."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_disc"
UA = {"User-Agent": "tess-drift-grok/1.0"}
RA = "150.6917"
DEC = "-52.3028"
GAIA = "5404908173836312448"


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


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160], flush=True)


def main() -> None:
    print("start last", flush=True)
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={RA}+{DEC}&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "vsx_cone_30b.tsv",
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=detail.top&oid=430247",
        CACHE / "vsx" / "detail_430247.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/MNRAS/486/1907&-c="
        + RA
        + "%2B"
        + DEC
        + "&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "asassn_cat2b.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/MNRAS/491/13&-c="
        + RA
        + "%2B"
        + DEC
        + "&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "asassn_cat5.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/358/vclassre&Source=" + GAIA,
        CACHE / "vizier" / "gaia_dr3_class.tsv",
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=GDS_J1002463-521810&output.format=ASCII",
        CACHE / "simbad" / "gds.txt",
    )
    fetch(
        "https://simbad.harvard.edu/simbad/sim-coo?Coord="
        + RA
        + "+"
        + DEC
        + "&Radius=30&Radius.unit=arcsec&output.format=ASCII",
        CACHE / "simbad" / "cone_harvard.txt",
        timeout=25,
    )
    fetch(
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode({"search_query": 'all:"GDS_J1002463-521810"', "start": 0, "max_results": 5}),
        CACHE / "arxiv" / "gds_retry.xml",
    )

    papers = {
        "petz": "2507.07174",
        "tzanidakis": "2603.10952",
        "hu_cbo": "2601.16828",
        "bailey": "2608.24009",
        "zakamska": "2507.05367",
        "shah": "2511.02581",
        "hu_bernhard": "2608.10779",
        "wolk": "2612.21476",
    }
    for name, aid in papers.items():
        fetch(f"https://ar5iv.labs.arxiv.org/html/{aid}", CACHE / "pages" / f"cite_{name}.html", timeout=50)
        time.sleep(0.4)

    ads('identifier:"GDS_J1002463-521810" OR full:"GDS_J1002463-521810"', "gds_exact")
    ads('full:"GDS_J1002463"', "gds_short")
    ads('full:"ASASSN-V J100246.00-521810.3" OR identifier:"ASASSN-V J100246.00-521810.3"', "asassn_exact")
    print("done last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
