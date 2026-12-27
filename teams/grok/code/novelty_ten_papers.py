"""Open Gaia DR4 and OpenOrbit papers and grep the novelty-ten ids."""
from __future__ import annotations

import shutil
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_ten"
OLD = ROOT / "cache" / "novelty_twelve" / "pages"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS = [
    "272082148",
    "63219967",
    "383190695",
    "419472072",
    "24077360",
    "288549085",
    "263306118",
    "243569925",
    "450338244",
    "26271720",
    "51172131",
    "77259751",
    "192818571",
    "429045307",
    "422252417",
    "20573436",
    "245131999",
    "210037094",
    "2080432443944740992",
    "3890176631331173376",
    "3851755945549889664",
    "1851500963259753856",
    "1379241370296128768",
    "3529538466688704640",
    "5820330811008642560",
    "1814186046872177792",
    "1445773647822084352",
    "6326203874565908224",
    "987186108294034560",
    "140972715124218496",
    "4056955945217837312",
    "1867154847749958784",
    "3733936029025094144",
    "1894035948532850560",
    "6085088293215565696",
    "2737047211652190720",
    "5593826360487373696",
    "9842072",
    "BX CrB",
]


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def extract_pdf(pdf: Path, txt: Path) -> None:
    try:
        from pypdf import PdfReader
    except Exception as exc:  # noqa: BLE001
        txt.write_text("pypdf missing: " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "no pypdf", flush=True)
        return
    try:
        reader = PdfReader(str(pdf))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        txt.write_text("\n".join(pages), encoding="utf-8")
        print("PDF", pdf.name, "pages", len(reader.pages), "chars", txt.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        txt.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "FAIL", type(exc).__name__, flush=True)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "MISSING", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [i for i in IDS if i in text]
    print("GREP", path.name, hits or "none", flush=True)


def main() -> None:
    pages = CACHE / "pages"
    pages.mkdir(parents=True, exist_ok=True)
    for name in (
        "islam_2612.32025.pdf",
        "islam_2612.32025.txt",
        "arenou_2612.04623.pdf",
        "arenou_2612.04623.txt",
        "gaia_2612.04293.pdf",
        "gaia_2612.04293.txt",
        "damerdji_2612.07386.pdf",
        "damerdji_2612.07386.txt",
        "kostov2024_2309.txt",
        "rowan2023.txt",
    ):
        src = OLD / name
        dest = pages / name
        if src.exists() and not dest.exists():
            shutil.copy2(src, dest)
            print("COPY", name, dest.stat().st_size, flush=True)
    fetch("https://arxiv.org/pdf/2612.30798", pages / "openorbit_2612.30798.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/html/2612.30798", pages / "openorbit_2612.30798.html")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.32025", pages / "islam_2612.32025.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.04623", pages / "arenou_2612.04623.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.04293", pages / "gaia_2612.04293.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.07386", pages / "damerdji_2612.07386.pdf")
    for pdf_name, txt_name in (
        ("openorbit_2612.30798.pdf", "openorbit_2612.30798.txt"),
        ("islam_2612.32025.pdf", "islam_2612.32025.txt"),
        ("arenou_2612.04623.pdf", "arenou_2612.04623.txt"),
        ("gaia_2612.04293.pdf", "gaia_2612.04293.txt"),
        ("damerdji_2612.07386.pdf", "damerdji_2612.07386.txt"),
    ):
        pdf = pages / pdf_name
        if pdf.exists() and pdf.stat().st_size > 1000 and not pdf.read_bytes()[:20].startswith(b"HTTP"):
            extract_pdf(pdf, pages / txt_name)
    for path in sorted(pages.glob("*.txt")) + sorted(pages.glob("*.html")):
        grep_file(path)
    print("done novelty_ten_papers", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
