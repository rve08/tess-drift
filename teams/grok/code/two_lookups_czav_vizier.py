"""Open Czavalinga CDS table if VizieR CFA has it."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups\vizier")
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
        "czavalinga_j.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=J/A+A/670/A75&-out.max=unlimited",
        "czavalinga_tic.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=J/A+A/670/A75&TIC=387107961&-out.max=unlimited",
        "czavalinga_cd.txt": "https://vizier.cfa.harvard.edu/viz-bin/asu-txt?-source=J/A+A/670/A75&-c=283.9092%20-62.4808&-c.rs=5",
    }
    for name, url in urls.items():
        print(name, fetch(url, CACHE / name), flush=True)


if __name__ == "__main__":
    main()
