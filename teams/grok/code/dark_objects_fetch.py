"""Fetch key papers for job 31-grok-b-compare-known."""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_objects"
PAGES = CACHE / "pages"
UA = {"User-Agent": "tess-drift-grok/1.0"}

ARXIV = [
    "1003.3694",
    "1001.5011",
    "1004.2464",
    "1205.0028",
    "1412.5127",
    "astro-ph/0303547",
    "1601.00135",
    "1602.06010",
    "astro-ph/0602352",
    "astro-ph/0312515",
    "2506.04914",
    "1401.1195",
    "1410.7678",
    "1212.6223",
    "1601.02228",
    "2306.12409",
    "2107.00662",
    "2507.03080",
    "2507.05367",
    "2511.02581",
    "2507.19594",
    "2601.16828",
    "2608.10779",
    "2612.21476",
    "2106.05300",
    "1108.4070",
    "1705.10346",
    "1608.07291",
    "1609.08485",
]


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def show(name: str, n: int = 12) -> None:
    rec = json.loads((CACHE / "ads" / f"{name}.json").read_text(encoding="utf-8"))
    print(f"\n== {name} n={rec.get('numFound')}")
    for d in (rec.get("docs") or [])[:n]:
        ids = d.get("identifier") or []
        arx = next((x for x in ids if str(x).startswith("arXiv:")), "")
        print(f"  {d.get('year')} {d.get('bibcode')} {arx} | {d.get('title')}")


def main() -> None:
    PAGES.mkdir(parents=True, exist_ok=True)
    for aid in ARXIV:
        safe = aid.replace("/", "_")
        fetch(f"https://arxiv.org/html/{aid}", PAGES / f"{safe}.html")
        time.sleep(0.25)
        html = PAGES / f"{safe}.html"
        if html.stat().st_size < 2000 or html.read_text(encoding="utf-8", errors="replace").startswith("HTTP"):
            fetch(f"https://ar5iv.labs.arxiv.org/html/{aid}", PAGES / f"{safe}_ar5iv.html")
            time.sleep(0.25)
        fetch(f"https://arxiv.org/pdf/{aid}.pdf", PAGES / f"{safe}.pdf")
        time.sleep(0.25)

    for name in ["asassn24fw", "asassn21js", "gaia_dr4_disc", "other_rings", "cite_24fw", "cite_bigdip", "elhc10_full", "v383sco_full"]:
        show(name)


if __name__ == "__main__":
    main()
