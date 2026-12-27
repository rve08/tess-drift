"""Extract text from opened PDFs for 16-novelty-bright-ones."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones" / "pages"

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader


def extract(name: str) -> None:
    src = CACHE / name
    dest = CACHE / (name + ".txt")
    if not src.exists() or src.stat().st_size < 200:
        print("SKIP", name)
        return
    head = src.read_bytes()[:20]
    if not head.startswith(b"%PDF"):
        print("NOTPDF", name, head[:40])
        return
    reader = PdfReader(str(src))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    dest.write_text(text, encoding="utf-8", errors="replace")
    print("TXT", dest.name, len(text), "pages", len(reader.pages))


if __name__ == "__main__":
    extract("ibvs4659.pdf")
    extract("ibvs4659b.pdf")
