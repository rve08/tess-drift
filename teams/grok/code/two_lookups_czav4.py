"""Open Czavalinga et al. arXiv 2212.02903 HTML."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups\arxiv")
UA = {"User-Agent": "tess-drift-grok/62"}
dest = CACHE / "2212.02903.html"
req = urllib.request.Request("https://arxiv.org/html/2212.02903", headers=UA)
try:
    dest.write_bytes(urllib.request.urlopen(req, timeout=90).read())
    print("OK", dest.stat().st_size)
except Exception as exc:
    dest.write_text(json.dumps({"error": str(exc)}), encoding="utf-8")
    print("FAIL", exc)
