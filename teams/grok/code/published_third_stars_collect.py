"""Open prior-check papers and VizieR tables for 59-grok-b. Save after each source."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars"
for sub in ("arxiv", "vizier", "pages", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOSTS = ["vizier.cfa.harvard.edu", "vizier.cds.unistra.fr"]


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def vizier(source: str, name: str, extra: str = "-out.max=5000") -> None:
    dest = CACHE / "vizier" / f"{name}.tsv"
    if dest.exists() and dest.stat().st_size > 200:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "Content-Type")):
            if "Error=" not in dest.read_text(encoding="utf-8", errors="replace")[:800]:
                print("SKIP", name, dest.stat().st_size, flush=True)
                return
    for host in HOSTS:
        url = f"https://{host}/viz-bin/asu-tsv?-source={source}&{extra}"
        if fetch(url, dest, timeout=60):
            text = dest.read_text(encoding="utf-8", errors="replace")
            if "Error=" in text[:1200] and "\n#" in text[:50]:
                print("VIZIER error", host, name, flush=True)
                continue
            if dest.stat().st_size > 200:
                return
        time.sleep(0.3)


def main() -> None:
    # Prior-check pages
    fetch("https://arxiv.org/html/2612.32025", CACHE / "arxiv" / "islam.html")
    fetch("https://arxiv.org/pdf/2612.32025", CACHE / "arxiv" / "islam.pdf")
    fetch("https://arxiv.org/abs/2612.32025", CACHE / "arxiv" / "islam_abs.html")
    fetch("https://zenodo.org/api/records/24817706", CACHE / "zenodo" / "24817706.json")
    fetch("https://zenodo.org/records/24817706", CACHE / "pages" / "zenodo_24817706.html")
    fetch("https://arxiv.org/html/2612.30798", CACHE / "arxiv" / "openorbit.html")

    # VizieR catalogues named by ADS yCat records or paper bibcodes
    vizier("J/MNRAS/455/4136", "borkovits2016_index")
    vizier("J/AJ/147/45", "conroy2014_index")
    vizier("J/MNRAS/485/2562", "hajdu2019_index")
    vizier("J/A+A/685/A43", "mitnyan2024_index")
    vizier("J/MNRAS/455/4136/table1", "borkovits2016_t1")
    vizier("J/MNRAS/455/4136/table2", "borkovits2016_t2")
    vizier("J/MNRAS/455/4136/table3", "borkovits2016_t3")
    vizier("J/MNRAS/455/4136/table4", "borkovits2016_t4")
    vizier("J/MNRAS/455/4136/table5", "borkovits2016_t5")
    vizier("J/AJ/147/45/table2", "conroy2014_t2")
    vizier("J/AJ/147/45/table3", "conroy2014_t3")
    vizier("J/MNRAS/485/2562/table1", "hajdu2019_t1")
    vizier("J/MNRAS/485/2562/table2", "hajdu2019_t2")
    vizier("J/A+A/685/A43/table1", "mitnyan2024_t1")
    vizier("J/A+A/685/A43/table2", "mitnyan2024_t2")
    vizier("J/A+A/685/A43/tablea1", "mitnyan2024_ta1")
    print("DONE collect", flush=True)


if __name__ == "__main__":
    main()
