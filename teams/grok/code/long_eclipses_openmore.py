"""Open remaining paper HTML pages. Short stdout."""
from __future__ import annotations

import urllib.request
from pathlib import Path

PAGES = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses" / "pages"
UA = {"User-Agent": "tess-drift-grok/1.0"}
urls = {
    "frandsen2013_html.html": "https://arxiv.org/html/1307.0314v1",
    "frandsen2013_pdf.pdf": "https://arxiv.org/pdf/1307.0314.pdf",
    "aa_frandsen.html": "https://www.aanda.org/articles/aa/abs/2013/08/aa21548-13/aa21548-13.html",
    "v1177_baavc_search.html": "https://www.google.com/search?q=V1177+Cassiopeiae+An+unusual+eclipsing+binary+BAAVC",
}
for name, url in urls.items():
    dest = PAGES / name
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        print(name, "ok", dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, type(exc).__name__, str(exc)[:80], flush=True)
