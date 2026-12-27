"""Retry OGLE ident download."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"
url = (
    "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ident"
    "&-out.max=500000&-out=Star,RAJ2000,DEJ2000"
)
dest = CACHE / "ogle_ident_all.tsv"
with urllib.request.urlopen(url, timeout=180) as resp:
    dest.write_bytes(resp.read())
text = dest.read_text(encoding="utf-8", errors="replace")
n = sum(1 for ln in text.splitlines() if ln.startswith("OGLE-BLG-ECL-"))
print(dest.stat().st_size, "stars", n, flush=True)
print(text[:400], flush=True)
print("LAST", text.strip().splitlines()[-1][:80], flush=True)
