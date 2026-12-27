"""Open remaining papers for 35-grok-novelty-eight."""
from __future__ import annotations

import sys
import time
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "novelty_twelve"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    pages = CACHE / "pages"
    viz = CACHE / "vizier"
    fetch("https://ar5iv.labs.arxiv.org/html/2309.14200", pages / "kostov2024_2309.html")
    time.sleep(1)
    fetch("https://arxiv.org/html/2309.14200", pages / "kostov2024_arxiv.html")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2309.14200", pages / "kostov2024_2309.pdf")
    time.sleep(1)
    fetch("https://ar5iv.labs.arxiv.org/html/2205.03934", pages / "zasche2022.html")
    time.sleep(1)
    fetch("https://arxiv.org/html/2205.03934", pages / "zasche2022_arxiv.html")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2205.03934", pages / "zasche2022.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2210.06486", pages / "rowan2023.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.32025", pages / "islam_2612.32025.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.07386", pages / "damerdji_2612.07386.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.04293", pages / "gaia_2612.04293.pdf")
    time.sleep(1)
    fetch("https://arxiv.org/pdf/2612.04623", pages / "arenou_2612.04623.pdf")
    time.sleep(0.3)
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A+A/664/A96&-out.max=200",
        viz / "zasche2022_full.tsv",
        timeout=50,
    )
    print("done novelty_twelve_papers", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
