"""Retry VizieR CDS for Czavalinga table and remaining VSX cones."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups\vizier_harvard")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok/62"}


def fetch(url: str, dest: Path) -> str:
    req = urllib.request.Request(url, headers=UA)
    try:
        dest.write_bytes(urllib.request.urlopen(req, timeout=90).read())
        return f"OK {dest.stat().st_size}"
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return f"FAIL {exc}"


def main() -> None:
    urls = {
        "czavalinga_cds.txt": "https://vizier.cds.unistra.fr/viz-bin/asu-txt?-source=J/A+A/670/A75&-out.max=unlimited",
        "czavalinga_cds_gaia.txt": "https://vizier.cds.unistra.fr/viz-bin/asu-txt?-source=J/A+A/670/A75&Gaia=6439558201924841600&-out.max=unlimited",
        "borkovits_2502_cds.txt": "https://vizier.cds.unistra.fr/viz-bin/asu-txt?-source=J/A+A/695/A209&-out.max=5",
        "vsx_396.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=214.68442%20-77.53161&-c.rs=2",
        "vsx_170185718.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=298.06383%2037.00159&-c.rs=2",
        "vsx_441738417.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=259.09050%2074.10991&-c.rs=2",
        "vsx_387107961.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=283.90921%20-62.48080&-c.rs=2",
        "vsx_176615103.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=87.54028%20-0.61168&-c.rs=2",
        "vsx_187261476.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=72.66405%2040.85792&-c.rs=2",
        "vsx_430002604.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=323.64904%2058.86047&-c.rs=2",
        "vsx_431878376.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=120.20292%20-19.55985&-c.rs=2",
        "vsx_170740143.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=B/vsx/vsx&-c=298.40982%2040.15676&-c.rs=2",
    }
    for name, url in urls.items():
        print(name, fetch(url, CACHE / name), flush=True)


if __name__ == "__main__":
    main()
