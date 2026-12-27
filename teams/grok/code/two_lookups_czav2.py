"""Find and open Czavalinga et al. 2023."""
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
        {
            "search_query": 'au:Czavalinga AND ti:"eclipse timing"',
            "start": 0,
            "max_results": 5,
        }
    )
    print("search", fetch(qurl, CACHE / "search_czavalinga2.xml"), flush=True)
    text = (CACHE / "search_czavalinga2.xml").read_text(encoding="utf-8", errors="replace")
    print(text[:1500], flush=True)


if __name__ == "__main__":
    main()
