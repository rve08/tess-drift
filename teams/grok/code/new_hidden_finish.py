"""Finish 29-grok-a: papers, Prsa, remaining Gaia. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars2.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, timeout: int = 45) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_bytes()[:80]
        if not head.startswith((b"HTTPError", b"URLError", b"Timeout", b"InvalidURL", b"OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return True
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


def tap(sql: str, name: str) -> bool:
    dest = CACHE / "gaia" / f"{name}.json"
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 10) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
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


def extract_pdf(src: Path, dest: Path) -> None:
    try:
        from pypdf import PdfReader
    except Exception:
        try:
            from PyPDF2 import PdfReader
        except Exception as exc:  # noqa: BLE001
            dest.write_text("PDF extract failed: " + type(exc).__name__, encoding="utf-8")
            print("PDF", src.name, "FAIL import", flush=True)
            return
    try:
        reader = PdfReader(str(src))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8")
        print("PDF", src.name, "pages", len(reader.pages), "chars", len(text), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text("PDF extract failed: " + type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", src.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id = 5383865857727257856",
        "dr4_src_152",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, goodness_of_fit, significance "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id = 6781133240123828608",
        "dr4_nss_926_gof",
    )
    ads('abs:"J112047.99-401142" OR abs:"112047.99-401142" OR full:"J112047.99-401142.8"', "swasp152b")
    ads('abs:"J044020+1103" OR abs:"044020+1103.1" OR full:"ASAS J044020+1103"', "asas373b")
    ads('abs:"J210918-4924" OR abs:"210918-4924.3" OR full:"ASAS J210918-4924"', "asas791b")
    ads('abs:"J175632.23+324804" OR abs:"J175632+324804" OR full:"ASASSN-V J175632"', "asn220")
    ads('full:"V1514 Her" OR abs:"V1514 Herculis" OR title:"V1514 Herculis"', "v1514c")
    ads('bibcode:2000IBVS.4895....1K', "ibvs4895")
    ads('bibcode:2019arXiv190909841B', "rrab2019")

    fetch(
        "https://ar5iv.labs.arxiv.org/html/1909.09841",
        CACHE / "pages" / "ar5iv_1909.09841.html",
        timeout=40,
    )
    fetch(
        "https://export.arxiv.org/pdf/1909.09841",
        CACHE / "pages" / "arxiv_1909.09841b.pdf",
        timeout=40,
    )
    fetch(
        "https://ui.adsabs.harvard.edu/link_gateway/2019arXiv190909841B/EPRINT_PDF",
        CACHE / "pages" / "rrab2019_ads.pdf",
        timeout=40,
    )

    for s in STARS:
        fetch(
            f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/258/16&TIC={s['tic']}&-out.max=5",
            CACHE / "vizier" / f"prsa_tic_{s['tic']}.tsv",
            timeout=35,
        )

    extract_pdf(CACHE / "pages" / "ibvs4895.pdf", CACHE / "pages" / "ibvs4895.txt")
    pdf = CACHE / "pages" / "arxiv_1909.09841.pdf"
    if pdf.exists() and pdf.stat().st_size > 1000:
        extract_pdf(pdf, CACHE / "pages" / "arxiv_1909.09841.txt")
    print("done finish", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
