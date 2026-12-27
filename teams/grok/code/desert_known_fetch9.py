"""Last Tang open-copy attempts and Zasche 2018 HTML."""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
UA = "tess-drift-grok/70 (research lookup)"


def fetch(url: str, dest: Path, timeout: int = 90) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def main() -> None:
    log = []
    urls = {
        "papers/tang_unpaywall.json": "https://api.unpaywall.org/v2/10.1016/j.newast.2025.102357?email=name@example.com",
        "papers/tang_crossref.json": "https://api.crossref.org/works/10.1016/j.newast.2025.102357",
        "papers/tang_arxiv_search.xml": "http://export.arxiv.org/api/query?search_query=ti:%22V551+Dra%22&start=0&max_results=5",
        "papers/zasche_2208.html": "https://arxiv.org/html/2208.04042",
        "arxiv/wuma_desert.xml": 'http://export.arxiv.org/api/query?search_query=all:%22W+UMa+desert%22&start=0&max_results=10',
    }
    for name, url in urls.items():
        log.append(fetch(url, CACHE / name))
        time.sleep(0.4)
    (CACHE / "fetch9_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch9 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
