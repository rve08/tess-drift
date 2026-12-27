"""Finish remaining opened evidence for 19-grok-a-novelty-four."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_four"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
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


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body))
            time.sleep(1.0)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__)
            time.sleep(3 + attempt * 3)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__)


def extract_pdf(src: Path, dest: Path) -> None:
    try:
        from pypdf import PdfReader
    except Exception:
        try:
            from PyPDF2 import PdfReader
        except Exception as exc:  # noqa: BLE001
            dest.write_text("PDF reader missing: " + str(exc), encoding="utf-8")
            print("PDF", src.name, "no reader")
            return
    try:
        reader = PdfReader(str(src))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8")
        print("PDF", src.name, "chars", len(text))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", src.name, "FAIL", type(exc).__name__)


def main() -> None:
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination, "
        "ascending_node FROM gaiadr4.nss_two_body_orbit "
        "WHERE source_id IN (1855731952724491520,452517621170612352)",
        "dr4_nss_full",
    )
    ads(
        'full:"EPOCH_ASTROMETRY" AND (full:eclipse OR full:eclipsing)',
        "epoch_astrometry_eb",
    )
    ads(
        'abs:"Gaia DR4" AND abs:eclipsing AND (abs:"epoch astrometry" OR abs:"along-scan" OR abs:"single measurement")',
        "dr4_epoch_abs",
    )
    ads(
        'full:"folded" AND full:Gaia AND full:eclipse AND full:astrometr* AND full:binary',
        "folded_gaia_eb",
    )
    ads('full:"HIP 102037" OR full:"Hip 102037"', "hip102037_full")
    ads('full:"TYC 2174-261-1" OR full:"TYC 2174-00261-1"', "tyc2174_full")
    ads('full:"TYC 3687-1661-1" OR full:"TYC 3687-01661-1"', "tyc3687_full")
    ads('full:"2MASS J02334804+5332079" OR full:"2MASS J20404227+2604451"', "twomass_names")
    ads('full:"ASASSN-V J023347.95+533208.0"', "asassn_j0233")
    ads('full:"V400 Vul" OR full:"V0400 Vul"', "v400_unquoted_full")

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=38.4502%2B53.5356&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "vsx_cone_249.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=310.1763%2B26.0791&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "vsx_cone_291.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=38.4502%2B53.5356&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "asassn_cone_249.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c=310.1763%2B26.0791&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "asassn_cone_291.tsv",
    )
    fetch(
        "https://arxiv.org/html/2512.20087",
        CACHE / "pages" / "xiao2026.html",
    )
    fetch(
        "https://ar5iv.labs.arxiv.org/html/2512.20087",
        CACHE / "pages" / "xiao2026_ar5iv.html",
    )
    fetch(
        "https://gea.esac.esa.int/archive/documentation/GDR4/",
        CACHE / "pages" / "gaia_dr4_docs.html",
    )

    extract_pdf(CACHE / "pages" / "ibvs4659.pdf", CACHE / "pages" / "ibvs4659.txt")
    extract_pdf(CACHE / "pages" / "pasternacki2011.pdf", CACHE / "pages" / "pasternacki2011.txt")
    extract_pdf(CACHE / "pages" / "islam2026.pdf", CACHE / "pages" / "islam2026.txt")


if __name__ == "__main__":
    main()
