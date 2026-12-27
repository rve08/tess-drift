"""Extract PDF text and fetch remaining Kostov tables."""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

from pypdf import PdfReader

CACHE = Path(__file__).resolve().parents[1] / "cache" / "novelty_twelve"
UA = {"User-Agent": "tess-drift-grok/1.0"}
NEEDLES = [
    "127011022",
    "202664216",
    "187663930",
    "353265013",
    "190498704",
    "45813458",
    "32304746",
    "144637761",
    "122501841",
    "390299306",
    "50492743",
    "278520683",
    "4516908390991003904",
    "5621637682477223040",
    "5419764053383299328",
    "3042596102832555648",
    "6004020789809996032",
    "5303294470289151104",
    "5947022175748224768",
    "4632931233072288896",
    "5194562975131598208",
    "5614373041669940480",
    "3046862100568754816",
    "416537374463489664",
    "TGV-102",
    "TGV-119",
    "072304",
]


def fetch(url: str, dest: Path) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=50) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def extract(pdf: Path) -> None:
    dest = pdf.with_suffix(".txt")
    try:
        reader = PdfReader(str(pdf))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8")
        hits = [n for n in NEEDLES if n in text]
        print("PDF", pdf.name, "pages", len(reader.pages), "chars", len(text), "hits", hits, flush=True)
    except Exception as exc:  # noqa: BLE001
        print("PDF", pdf.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    viz = CACHE / "vizier"
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/527/3995/targets&-out.max=200",
        viz / "kostov2024_targets_full.tsv",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/527/3995/bincomp&-out.max=250",
        viz / "kostov2024_bincomp_full.tsv",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A+A/664/A96/table2&-out.max=200",
        viz / "zasche2022_table2.tsv",
    )
    for pdf in sorted((CACHE / "pages").glob("*.pdf")):
        extract(pdf)
    print("done extract", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
