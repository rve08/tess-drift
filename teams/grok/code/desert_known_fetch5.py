"""Open remaining papers named by SIMBAD/ADS and retry last Gaia EB query."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
UA = "tess-drift-grok/70 (research lookup)"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url: str, dest: Path, timeout: int = 180) -> dict:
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


def tap(query: str, dest: Path) -> dict:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    req = urllib.request.Request(
        TAP, data=data, headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "url": "TAP", "bytes": dest.stat().st_size}
    except Exception as exc:
        dest.write_text(json.dumps({"query": query, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": "TAP"}


def main() -> None:
    log = []
    rec = {"ok": False}
    for _ in range(6):
        rec = tap(
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            "WHERE source_id IN (5493098592736312448)",
            CACHE / "gaia" / "dr4_eb_3.json",
        )
        if rec.get("ok"):
            break
        time.sleep(4)
    log.append(rec)

    papers = {
        "green_2211.html": "https://arxiv.org/html/2211.06194",
        "zari_1810.html": "https://arxiv.org/html/1810.09819",
        "borkovits_2201.html": "https://arxiv.org/html/2201.01243",
        "tang_newa.html": "https://www.sciencedirect.com/science/article/pii/S1384107625000345",
        "tang_doi.html": "https://doi.org/10.1016/j.newast.2024.102357",
        "unpaywall_tang.json": "https://api.unpaywall.org/v2/10.1016/j.newast.2024.102357?email=tess-drift-grok@example.com",
        "unpaywall_tang2.json": "https://api.unpaywall.org/v2/10.1016/j.newast.2025.102357?email=tess-drift-grok@example.com",
        "mitnyan_html.html": "https://arxiv.org/html/2402.01486",
        "borkovits_2502.html": "https://arxiv.org/html/2502.09480",
        "siopis_search.xml": "http://export.arxiv.org/api/query?search_query=ti:%22astrophysical+modelling%22+AND+au:Siopis&start=0&max_results=5",
        "holl_search2.xml": "http://export.arxiv.org/api/query?search_query=au:Holl+AND+ti:eclipsing+AND+all:DR4&start=0&max_results=10",
    }
    for name, url in papers.items():
        dest = CACHE / ("arxiv" if name.endswith(".xml") else "papers") / name
        log.append(fetch(url, dest))
        time.sleep(0.35)

    (CACHE / "fetch5_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch5 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
