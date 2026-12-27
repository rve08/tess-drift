"""Close remaining novelty gaps: AU Pup papers, 2MASS ADS, extra PDFs."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "night_finds"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_bytes()[:40]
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


def ads(q: str, name: str, rows: int = 25, start: int = 0) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": start}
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
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.3)


def extract_pdf(pdf: Path, txt: Path) -> None:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf))
    txt.write_text("\n".join((p.extract_text() or "") for p in reader.pages), encoding="utf-8")
    print("PDF", pdf.name, len(reader.pages), txt.stat().st_size, flush=True)


def main() -> None:
    ads('full:"AU Pup"', "aupup_p2", rows=25, start=25)
    ads('full:"AU Pup"', "aupup_p3", rows=25, start=50)
    ads('full:"AU Pup"', "aupup_p4", rows=25, start=75)
    ads('title:"AU Pup" OR title:"AU Puppis"', "aupup_title", rows=25)
    ads('abs:"AU Pup" AND (abs:apsidal OR abs:"third" OR abs:triple OR abs:"period change" OR abs:"eclipse timing")', "aupup_abs", rows=20)
    ads('full:"AU Puppis"', "aupuppis", rows=20)
    ads('full:"V0402 Cen"', "v0402cen", rows=15)
    ads('full:"HD 118992" OR identifier:"HD118992"', "hd118992b", rows=10)
    ads('full:"HD 143660" OR identifier:"HD143660"', "hd143660b", rows=10)
    ads('year:2026 AND (abs:tipping OR abs:"changing eclipse" OR abs:"eclipse depth") AND abs:TESS', "tipping_2026", rows=20)
    ads('year:2026 AND abs:"Gaia DR4" AND (abs:quadruple OR abs:"fourth body" OR abs:"four stars")', "dr4_quad_2026", rows=15)

    for s in STARS:
        names = s.get("names") or ""
        twomass = ""
        for part in names.split(","):
            part = part.strip()
            if part.startswith("2MASS "):
                twomass = part.replace("2MASS ", "")
        if twomass:
            ads(f'full:"{twomass}"', f"twomass_{s['tic']}", rows=8)
        ads(f'full:"{s["gaia_dr2"]}"', f"dr2_{s['tic']}", rows=8)

    fetch("https://arxiv.org/pdf/1510.06134", CACHE / "pages" / "li_2015.pdf")
    fetch("https://arxiv.org/pdf/1002.2729", CACHE / "pages" / "zhou_2010.pdf")
    fetch("https://arxiv.org/html/1510.06134", CACHE / "pages" / "li_2015.html")
    fetch(
        "https://www.sai.msu.su/gcvs/gcvs/iii/vartype.txt",
        CACHE / "pages" / "gcvs_vartype.txt",
        timeout=30,
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=about.vartypes",
        CACHE / "pages" / "vsx_vartypes.html",
        timeout=30,
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=AU%20Pup&-out.max=5",
        CACHE / "vizier" / "gcvs_aupup.tsv",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=AU%20Pup&-out.max=5",
        CACHE / "vizier" / "vsx_aupup.tsv",
    )

    for pdf_name in ("li_2015.pdf", "zhou_2010.pdf"):
        pdf = CACHE / "pages" / pdf_name
        if pdf.exists() and pdf.stat().st_size > 1000 and not pdf.read_bytes()[:8].startswith(b"HTTP"):
            extract_pdf(pdf, pdf.with_suffix(".txt"))

    ids = [s["tic"] for s in STARS] + [s["gaia_dr3"] for s in STARS]
    ids += ["HD 143660", "HD143660", "AU Pup", "V402 Cen", "V0402 Cen", "GT Lup"]
    for path in (
        CACHE / "pages" / "li_2015.txt",
        CACHE / "pages" / "li_2015.html",
        CACHE / "pages" / "zhou_2010.txt",
        CACHE / "pages" / "gcvs_vartype.txt",
        CACHE / "pages" / "vsx_vartypes.html",
        CACHE / "pages" / "thornton_2512.07934.txt",
    ):
        if not path.exists():
            print("GREP", path.name, "MISSING", flush=True)
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [i for i in ids if i in text]
        print("GREP", path.name, hits or "none", flush=True)
    print("done night_finds_gaps", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
