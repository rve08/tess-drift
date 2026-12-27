"""Extract PDF text for 59-grok-a paper greps."""
from __future__ import annotations

import sys
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triple_eclipses_known"
OUT = CACHE / "extract"
OUT.mkdir(parents=True, exist_ok=True)

IDS = [
    "421256472",
    "270848701",
    "353151196",
    "322159738",
    "170740143",
    "320829443",
    "57403673",
    "141875983",
    "396654438",
    "5772491919057111424",
    "5329503318496519680",
    "4515264384911734016",
    "270031882460719360",
    "2073575717651114752",
    "4583434208889857152",
    "5399303172779467776",
    "1561491847871239680",
    "5786621090154074240",
    "DM Sge",
    "KIC 5039441",
    "KOI-6125",
    "NSVS 8133638",
    "NSVS 2729390",
]


def extract(pdf: Path) -> Path:
    dest = OUT / (pdf.stem + ".txt")
    if dest.exists() and dest.stat().st_size > 200:
        print("skip", dest.name, dest.stat().st_size, flush=True)
        return dest
    try:
        reader = PdfReader(str(pdf))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8", errors="replace")
        print("extract", pdf.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("FAIL", pdf.name, type(exc).__name__, flush=True)
    return dest


def main() -> None:
    pdfs = sorted((CACHE / "arxiv").glob("*.pdf"))
    print("pdfs", len(pdfs), flush=True)
    hits = []
    for pdf in pdfs:
        dest = extract(pdf)
        text = dest.read_text(encoding="utf-8", errors="replace")
        found = [i for i in IDS if i in text]
        if found:
            hits.append((pdf.name, found))
            print("HIT", pdf.name, found, flush=True)
    (OUT / "hits.txt").write_text(
        "\n".join(f"{name}: {found}" for name, found in hits) or "no hits",
        encoding="utf-8",
    )
    print("done extract", len(hits), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
