"""Last quote extraction and missing-paper page fetches for 74-grok-a-references."""
from __future__ import annotations

import json
import re
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(r".\teams\grok\cache\references")
OUT = ROOT / "last_quotes.txt"
UA = {"User-Agent": "tess-drift-grok/74 (reference check; polite)"}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def strip_html(raw: str) -> str:
    p = TextExtractor()
    try:
        p.feed(raw)
    except Exception:
        return re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", " ".join(p.parts))


def fetch(url: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 200:
        return dest.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    dest.write_bytes(data)
    time.sleep(0.4)
    return data.decode("utf-8", errors="replace")


def snippets(text: str, needle: str, n: int = 3, width: int = 180) -> list[str]:
    out = []
    low = text.lower()
    nd = needle.lower()
    start = 0
    while len(out) < n:
        i = low.find(nd, start)
        if i < 0:
            break
        a = max(0, i - 40)
        b = min(len(text), i + width)
        out.append(text[a:b].replace("\n", " "))
        start = i + len(nd)
    return out


lines: list[str] = []

# Remaining local pages
local = {
    "mkrtichian": ROOT / "journal" / "mdpi_mkrtichian.html",
    "stasiulis": ROOT / "zenodo" / "stasiulis_html.json",
    "canli_zenodo": ROOT / "zenodo" / "canli_html.json",
    "thornton": ROOT / "arxiv" / "2512.07934.html",
    "jiang": ROOT / "arxiv" / "2608.13269.html",
    "claret": ROOT / "arxiv" / "2107.10765.html",
    "conroy2020": ROOT / "arxiv" / "2006.16951.html",
    "kostov2022": ROOT / "arxiv" / "2202.05790.html",
    "kostov2024": ROOT / "arxiv" / "2309.14200.html",
    "ricker": ROOT / "arxiv" / "1406.0151.html",
    "bellm": ROOT / "arxiv" / "1902.01932.html",
    "czavalinga": ROOT / "arxiv" / "2212.02903.html",
    "islam": ROOT / "arxiv" / "2612.32025.html",
    "elbadry": ROOT / "arxiv" / "2612.30798.html",
    "rappaport": ROOT / "arxiv" / "2609.25332.html",
    "borkovits2025": ROOT / "arxiv" / "2502.09480.html",
    "mitnyan": ROOT / "arxiv" / "2402.01486.html",
    "huang": ROOT / "arxiv" / "2011.06459.html",
}
needles = {
    "mkrtichian": ["V548", "mass-accreting", "pulsat", "Algol"],
    "stasiulis": ["Danielius", "74", "95", "changing", "2026-12-24", "450662599", "453535118"],
    "canli_zenodo": ["Canli", "2026-12-23", "421256472", "eclipse"],
    "thornton": ["27 candidate", "k_i = 0.01", "k_2", "circumbinary"],
    "jiang": ["CH Ind", "SW CMa", "Neither system", "tides"],
    "claret": ["k_2", "k2", "observed", "0.01"],
    "conroy2020": ["PHOEBE", "inverse problem"],
    "kostov2022": ["97", "quadruple", "doubly eclipsing"],
    "kostov2024": ["101", "quadruple"],
    "ricker": ["TESS", "Transiting Exoplanet"],
    "bellm": ["Zwicky Transient Facility", "ZTF"],
    "czavalinga": ["331549024", "139.94", "V551"],
    "islam": ["1,668", "1668", "nine of", "9 of the 10", "Kepler", "158631654", "2102510053312028928"],
    "elbadry": ["four million", "4.14 million", "150085705", "5593826360487373696", "eclipsing"],
    "rappaport": ["contact binary", "triply eclipsing", "do not know"],
    "borkovits2025": ["40-150", "W UMa desert", "5039441", "third-body eclipse"],
    "mitnyan": ["W UMa desert", "40", "150 day", "264218477"],
    "huang": ["Quick Look Pipeline", "QLP", "TESS-SPOC"],
}

for key, path in local.items():
    lines.append(f"\n===== {key} exists={path.exists()} =====")
    if not path.exists():
        continue
    text = strip_html(path.read_text(encoding="utf-8", errors="replace"))
    lines.append(text[:220])
    for nd in needles[key]:
        hits = snippets(text, nd)
        lines.append(f"-- {nd}: {len(hits)} shown")
        for h in hits:
            lines.append("   " + h)

# Tang ADS abstract
tang = ROOT / "ads" / "Tang2025abs.json"
if tang.exists():
    doc = json.loads(tang.read_text(encoding="utf-8"))["response"]["docs"][0]
    lines.append("\n===== Tang ADS abstract =====")
    lines.append(doc.get("abstract", "")[:800])

# Missing-paper pages to open
fetches = [
    ("https://arxiv.org/abs/2612.06191", ROOT / "search" / "gaia_dr4_abs.html"),
    ("https://arxiv.org/abs/2403.12041", ROOT / "search" / "rappaport2024_abs.html"),
    ("https://arxiv.org/abs/2510.04565", ROOT / "search" / "borkovits2025ten_abs.html"),
    ("https://arxiv.org/abs/2610.31200", ROOT / "search" / "borkovits2026eight_abs.html"),
    ("https://arxiv.org/abs/2301.13810", ROOT / "search" / "rappaport2023nine_abs.html"),
    ("https://arxiv.org/abs/2309.01639", ROOT / "search" / "czavalinga2023four_abs.html"),
    ("https://arxiv.org/abs/2204.02539", ROOT / "search" / "rappaport2022six_abs.html"),
    ("https://arxiv.org/abs/2301.13521", ROOT / "search" / "zasche2023_abs.html"),
    ("https://arxiv.org/abs/1102.0562", ROOT / "search" / "carter2011_abs.html"),
    ("https://arxiv.org/abs/1202.2196", ROOT / "search" / "derekas2011_abs.html"),
    ("https://arxiv.org/abs/2211.00929", ROOT / "search" / "mowlavi2023_abs.html"),
    ("https://arxiv.org/abs/2508.04272", ROOT / "search" / "holgado2025_abs.html"),
    ("https://arxiv.org/abs/1803.06392", ROOT / "search" / "gibson2018_abs.html"),
    ("https://arxiv.org/abs/astro-ph/0303547", ROOT / "search" / "graczyk2003_abs.html"),
    ("https://arxiv.org/abs/1609.08135", ROOT / "search" / "phoebe2016_abs.html"),
    ("https://ui.adsabs.harvard.edu/abs/2026RNAAS..10..226R/abstract", ROOT / "search" / "ruocco2026_ads.html"),
    ("https://ui.adsabs.harvard.edu/abs/2026RNAAS..10..323C/abstract", ROOT / "search" / "chopard2026_ads.html"),
    ("https://ui.adsabs.harvard.edu/abs/2025ARep...69..581K/abstract", ROOT / "search" / "khaliullina2025_ads.html"),
    ("https://ui.adsabs.harvard.edu/abs/1999MNRAS.303..521M/abstract", ROOT / "search" / "mikolajewski1999_ads.html"),
    ("https://ui.adsabs.harvard.edu/abs/2024ApJ...974...25K/abstract", ROOT / "search" / "kostov2024tic_ads.html"),
    ("https://ui.adsabs.harvard.edu/abs/2025NewA..11702357T/abstract", ROOT / "search" / "tang2025_ads.html"),
]

failed = []
for url, dest in fetches:
    try:
        html = fetch(url, dest)
        text = strip_html(html)
        lines.append(f"\n===== FETCH {url} =====")
        lines.append(text[:500])
    except Exception as exc:
        failed.append(f"{url}: {exc}")
        lines.append(f"\n===== FETCH FAIL {url}: {exc} =====")

# Stasiulis files if a zip is already cached
for p in (ROOT / "zenodo").glob("*"):
    lines.append(f"zenodo file: {p.name} {p.stat().st_size}")

OUT.write_text("\n".join(lines), encoding="utf-8")
print("wrote", OUT, "chars", OUT.stat().st_size)
print("failed", len(failed))
for f in failed:
    print(f)
