"""Extract second IBVS PDF. Short stdout."""
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden" / "pages"
src = CACHE / "ibvs4895_adsabs.pdf"
dest = CACHE / "ibvs4895_adsabs.txt"
from pypdf import PdfReader

reader = PdfReader(str(src))
text = "\n".join((page.extract_text() or "") for page in reader.pages)
dest.write_text(text, encoding="utf-8")
print("pages", len(reader.pages), "chars", len(text), "V1514", "V1514" in text, "Her", "Her" in text)
for needle in ("V1514 Her", "V 1514 Her", "1514 Her", "V1514"):
    print(needle, text.find(needle))
