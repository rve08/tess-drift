from pathlib import Path
from pypdf import PdfReader

src = Path(r".\teams\grok\cache\desert_known\papers\ibvs6033.pdf")
if not src.exists() or src.stat().st_size < 1000:
    src = Path(r".\teams\grok\cache\desert_known\papers\ibvs_6033.html")
out = Path(r".\teams\grok\cache\desert_known\papers\ibvs6033.txt")
reader = PdfReader(str(src))
text = "\n".join((page.extract_text() or "") for page in reader.pages)
out.write_text(text, encoding="utf-8")
print(f"pages={len(reader.pages)} chars={len(text)}")
print(text[:2500])
