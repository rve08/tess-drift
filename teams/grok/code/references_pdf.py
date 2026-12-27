"""Extract Canli PDF text if a PDF library is available."""
from pathlib import Path

pdf = Path(r".\teams\grok\cache\references\zenodo\canli_pdf")
out = Path(r".\teams\grok\cache\references\zenodo\canli_pdf.txt")
text = ""
err = []
for mod in ("pypdf", "PyPDF2", "fitz"):
    try:
        if mod == "fitz":
            import fitz
            doc = fitz.open(pdf)
            text = "\n".join(page.get_text() for page in doc)
        elif mod == "pypdf":
            from pypdf import PdfReader
            reader = PdfReader(str(pdf))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        else:
            from PyPDF2 import PdfReader
            reader = PdfReader(str(pdf))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        break
    except Exception as exc:
        err.append(f"{mod}: {exc}")
if not text:
    # fallback: raw strings
    raw = pdf.read_bytes()
    text = raw.decode("latin-1", errors="replace")
    text = "RAW_FALLBACK\n" + text[:5000]
out.write_text(text, encoding="utf-8")
print("chars", len(text), "errs", err)
print(text[:800])
