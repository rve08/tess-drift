"""Open remaining 2022-2026 quadruple papers and extract Kinnunen PDF text."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "second_disc_laps"
UA = {"User-Agent": "tess-drift-grok/1.0"}
NEEDLES = [
    "458740670",
    "271186951",
    "414475823",
    "466187603",
    "29046597",
    "5351127310598407680",
    "5329659041142860032",
    "5880732619728164736",
    "5240486208614271488",
    "5328736825763543680",
    "V0339",
    "V339 Cas",
    "284435532",
    "427087807010098048",
]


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


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def grep(path: Path) -> None:
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, ",".join(hits) if hits else "none", path.stat().st_size, flush=True)


def main() -> None:
    print("start a4 finish", flush=True)
    pages = [
        ("https://arxiv.org/html/2205.03934", "zasche2022.html"),
        ("https://ar5iv.labs.arxiv.org/html/2205.03934", "zasche2022_ar5iv.html"),
        ("https://arxiv.org/html/2407.01160", "zasche2024.html"),
        ("https://arxiv.org/html/2608.22935", "zasche2025.html"),
        ("https://arxiv.org/pdf/2205.03934", "zasche2022.pdf"),
        ("https://www.aanda.org/articles/aa/full_html/2022/08/aa44008-22/aa44008-22.html", "zasche2022_aa.html"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/664/A96&-out.max=unlimited", "zasche2022_vizier.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/687/A6&-out.max=unlimited", "zasche2024_vizier.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/702/A234&-out.max=unlimited", "zasche2025_vizier.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/156/dr8&-c=9.490718%2060.373201&-c.rs=30&-out.max=20", "lamost_dr8.tsv"),
        ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/164/dr5&-c=9.490718%2060.373201&-c.rs=30&-out.max=20&-out=Target&-out=RAJ2000&-out=DEJ2000&-out=subclass&-out=class", "lamost_dr5_cone.tsv"),
    ]
    for url, name in pages:
        dest = CACHE / ("vizier" if name.endswith(".tsv") else "pages") / name
        fetch(url, dest)
        if dest.exists() and dest.stat().st_size > 200:
            grep(dest)

    pdf = CACHE / "pages" / "kinnunen2000.pdf"
    txt = CACHE / "pages" / "kinnunen2000.txt"
    try:
        import pypdf

        reader = pypdf.PdfReader(str(pdf))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        txt.write_text(text, encoding="utf-8")
        print("PDF kinnunen", len(text), flush=True)
        grep(txt)
    except Exception as exc:  # noqa: BLE001
        try:
            import PyPDF2

            reader = PyPDF2.PdfReader(str(pdf))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            txt.write_text(text, encoding="utf-8")
            print("PDF kinnunen", len(text), flush=True)
            grep(txt)
        except Exception as exc2:  # noqa: BLE001
            txt.write_text(type(exc).__name__ + " / " + type(exc2).__name__, encoding="utf-8")
            print("PDF kinnunen FAIL", type(exc).__name__, type(exc2).__name__, flush=True)

    ads('bibcode:2026AJ....171...29K OR title:"Kostov" AND year:2026 AND abs:quadruple', "kostov2026")
    ads('author:"Vaessen" AND year:2022-2026 AND (abs:quadruple OR abs:"2+2" OR abs:TESS OR abs:eclips)', "vaessen_quad2")
    ads('author:"Adam" AND year:2022-2026 AND (abs:quadruple OR abs:TESS OR abs:eclipsing)', "adam_quad2")
    ads('full:"V0339 Cas" OR full:"V0339Cas"', "v0339_only")
    print("done a4 finish", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
