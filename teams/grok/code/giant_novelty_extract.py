"""Extract and grep giant-novelty papers."""
from __future__ import annotations

from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "giant_novelty" / "pages"
IDS = [
    "5593826360487373696",
    "150085705",
    "07482343-3423053",
    "ASASSN-V J074823.43-342305.3",
    "TYC 279-024162",
    "279-024162",
    "J074823.43-342305",
]


def extract(pdf: Path, txt: Path) -> None:
    from pypdf import PdfReader

    try:
        reader = PdfReader(str(pdf))
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
        txt.write_text(text, encoding="utf-8")
        print("PDF", pdf.name, "pages", len(reader.pages), "chars", len(text), flush=True)
    except Exception as exc:  # noqa: BLE001
        txt.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    for pdf in sorted(CACHE.glob("*.pdf")):
        txt = pdf.with_suffix(".txt")
        if pdf.stat().st_size > 1000 and not pdf.read_bytes()[:8].startswith(b"HTTP"):
            extract(pdf, txt)
    for path in sorted(CACHE.glob("*.txt")) + sorted(CACHE.glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [i for i in IDS if i in text]
        print("GREP", path.name, hits or "none", flush=True)


if __name__ == "__main__":
    main()
