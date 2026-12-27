"""Extract text from the opened SKF 237 PDF."""
from __future__ import annotations

from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pages" / "skf237.html"
OUT = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pages" / "skf237.txt"


def main() -> None:
    try:
        from pypdf import PdfReader
    except ImportError:
        from PyPDF2 import PdfReader
    reader = PdfReader(str(SRC))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    OUT.write_text(text, encoding="utf-8")
    print("pages", len(reader.pages), "chars", len(text), flush=True)


if __name__ == "__main__":
    main()
