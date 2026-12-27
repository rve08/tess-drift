"""Last novelty fetches: type notes, AU Pup papers, 2026 lists."""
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
IDS = [
    "450662599",
    "453535118",
    "349202681",
    "311730600",
    "115396972",
    "343482122",
    "386212252",
    "313490382",
    "136272989",
    "182835633",
    "155891372",
    "276984693",
    "108039145",
    "6054925704310074112",
    "6064520386343724032",
    "5615836663438325632",
    "5855910831165802880",
    "4533913957533027328",
    "5832340398580067328",
    "3028014688866810880",
    "5865138280773978752",
    "5887322645791811584",
    "5527430980754786048",
    "5696313316780043904",
    "2193616755020113536",
    "4283928547184327680",
    "AU Pup",
    "V402 Cen",
    "GT Lup",
    "HD 143660",
    "HD 118992",
    "NSVS 3243380",
]


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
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


def ads(q: str, name: str, rows: int = 25) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows}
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
    time.sleep(0.3)


def extract_pdf(pdf: Path, txt: Path) -> None:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf))
    txt.write_text("\n".join((p.extract_text() or "") for p in reader.pages), encoding="utf-8")
    print("PDF", pdf.name, len(reader.pages), txt.stat().st_size, flush=True)


def grep(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "MISSING", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [i for i in IDS if i in text]
    print("GREP", path.name, hits or "none", flush=True)


def main() -> None:
    fetch(
        "https://vizier.cds.unistra.fr/viz-bin/getCatFile?-plus=-%2b&B/gcvs",
        CACHE / "pages" / "gcvs_readme.txt",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/getCatFile?-plus=-%2b&B/gcvs",
        CACHE / "pages" / "gcvs_readme_cfa.txt",
    )
    fetch(
        "https://vizier.cds.unistra.fr/viz-bin/getCatFile?-plus=-%2b&B/vsx",
        CACHE / "pages" / "vsx_readme.txt",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vartype&-out.max=200",
        CACHE / "pages" / "vsx_vartype_table.tsv",
    )
    fetch(
        "https://www.sai.msu.su/gcvs/gcvs/vartype.htm",
        CACHE / "pages" / "gcvs_vartype.htm",
        timeout=25,
    )
    fetch(
        "https://articles.adsabs.harvard.edu/pdf/1978ApJ...222..917L",
        CACHE / "pages" / "leung_1978.pdf",
    )
    fetch(
        "https://articles.adsabs.harvard.edu/pdf/1972A%26A....17..362B",
        CACHE / "pages" / "bossen_1972.pdf",
    )
    fetch(
        "https://articles.adsabs.harvard.edu/pdf/1968AJ.....73.1024C",
        CACHE / "pages" / "chambliss_1968.pdf",
    )
    fetch("https://arxiv.org/pdf/2612.21015", CACHE / "pages" / "hidden22_2612.21015.pdf")
    fetch("https://arxiv.org/pdf/2604.04004", CACHE / "pages" / "borkovits_2604.04004.pdf")
    fetch("https://arxiv.org/pdf/2510.27470", CACHE / "pages" / "kostov_2510.27470.pdf")
    fetch("https://arxiv.org/pdf/2610.31200", CACHE / "pages" / "borkovits_2610.31200.pdf")
    ads("bibcode:2025AJ....170..331B", "baum_2025", rows=3)
    fetch(
        "https://ui.adsabs.harvard.edu/abs/2025AJ....170..331B/abstract",
        CACHE / "pages" / "baum_2025_abs.html",
        timeout=40,
    )
    ads('full:"AU Pup" AND (apsidal OR "apsides" OR "period change" OR "third light" OR triple)', "aupup_clock", rows=20)
    ads('title:"AU Pup" OR title:"AU Puppis"', "aupup_title2", rows=10)

    for pdf_name in (
        "leung_1978.pdf",
        "bossen_1972.pdf",
        "chambliss_1968.pdf",
        "hidden22_2612.21015.pdf",
        "borkovits_2604.04004.pdf",
        "kostov_2510.27470.pdf",
        "borkovits_2610.31200.pdf",
    ):
        pdf = CACHE / "pages" / pdf_name
        if pdf.exists() and pdf.stat().st_size > 2000 and pdf.read_bytes()[:4] == b"%PDF":
            extract_pdf(pdf, pdf.with_suffix(".txt"))
            grep(pdf.with_suffix(".txt"))
        else:
            print("PDF skip", pdf_name, flush=True)

    for name in (
        "gcvs_readme.txt",
        "gcvs_readme_cfa.txt",
        "vsx_readme.txt",
        "vsx_vartype_table.tsv",
        "gcvs_vartype.htm",
    ):
        path = CACHE / "pages" / name
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            print("TYPEFILE", name, "KE" in text, "apsid" in text.lower(), flush=True)
            for line in text.splitlines():
                if "KE" in line or "apsid" in line.lower() or "Apsid" in line:
                    print("TYPELINE", name, line[:200], flush=True)

    # Retry SIMBAD TAP for one star.
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+108039145&output.format=ASCII",
        CACHE / "simbad" / "retry_108039145.txt",
        timeout=25,
    )
    fetch(
        "https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+108039145&output.format=ASCII",
        CACHE / "simbad" / "retry_harvard_108039145.txt",
        timeout=25,
    )
    print("done night_finds_final", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
