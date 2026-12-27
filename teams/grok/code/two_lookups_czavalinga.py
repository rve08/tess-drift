"""Open Czavalinga 2023 arXiv search and HTML if present."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups\arxiv")
UA = {"User-Agent": "tess-drift-grok/62"}


def fetch(url: str, dest: Path) -> str:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        return f"OK {dest.stat().st_size}"
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return f"FAIL {exc}"


def main() -> None:
    qurl = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": 'all:Czavalinga AND all:"CD-62"', "start": 0, "max_results": 5}
    )
    print("search", fetch(qurl, CACHE / "search_czavalinga.xml"), flush=True)
    print("html", fetch("https://arxiv.org/html/2303.04156", CACHE / "2303.04156.html"), flush=True)
    # Gaia DR3 NSS paper often cited as 2206.05595 / 2023A&A 674 A34; also try A&A 670 A75 candidate
    print("html2", fetch("https://arxiv.org/html/2206.05595", CACHE / "2206.05595.html"), flush=True)


if __name__ == "__main__":
    main()
