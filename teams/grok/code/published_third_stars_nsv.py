"""Look up NSV 14698 in VizieR VSX."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

dest = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos" / "nsv14698.tsv"
url = (
    "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name="
    + urllib.parse.quote("NSV 14698")
    + "&-out=Name,RAJ2000,DEJ2000,max"
)
with urllib.request.urlopen(url, timeout=40) as resp:
    dest.write_bytes(resp.read())
print(dest.read_text(encoding="utf-8", errors="replace")[-600:])
