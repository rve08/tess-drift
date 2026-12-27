"""Extract remaining bits needed for the references report."""
from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(r".\teams\grok\cache\references")
OUT = ROOT / "final_bits.txt"
TOKEN = os.environ.get("ADS_TOKEN", "")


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
    p.feed(raw)
    return re.sub(r"\s+", " ", " ".join(p.parts))


def ads(q: str, dest: Path) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    params = urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,author,year,pub,volume,page,identifier,doi,abstract",
            "rows": 5,
        }
    )
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + params
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    dest.write_bytes(data)
    return json.loads(data.decode("utf-8"))


lines: list[str] = []

mk = strip_html((ROOT / "journal" / "galaxies_mkrtichian.html").read_text(encoding="utf-8", errors="replace"))
i = mk.find("V548 Cyg")
lines.append("MKRTICHIAN V548 CONTEXT:")
lines.append(mk[max(0, i - 80) : i + 160] if i >= 0 else "NOT FOUND")
lines.append("MKRTICHIAN TABLE CAPTION:")
j = mk.find("The list of 49 new oEA")
lines.append(mk[j : j + 280] if j >= 0 else "NOT FOUND")

th = strip_html((ROOT / "arxiv" / "2512.07934.html").read_text(encoding="utf-8", errors="replace"))
for needle in ["k_i = 0.01", "k i = 0.01", "We adopt", "0.01"]:
    k = th.find(needle)
    lines.append(f"THORNTON {needle!r} idx={k}")
    if k >= 0:
        lines.append(th[max(0, k - 80) : k + 120])

# search Thornton for adopt k
m = re.search(r".{0,80}adopt.{0,80}0\.01.{0,40}", th, flags=re.I)
lines.append("THORNTON adopt/0.01: " + (m.group(0) if m else "NONE"))
m = re.search(r".{0,60}k.{0,20}0\.01.{0,40}", th)
lines.append("THORNTON k 0.01: " + (m.group(0) if m else "NONE"))

islam = strip_html((ROOT / "arxiv" / "2612.32025.html").read_text(encoding="utf-8", errors="replace"))
k = islam.find("2102510053312028928")
lines.append("ISLAM GAIA CONTEXT:")
lines.append(islam[max(0, k - 100) : k + 180] if k >= 0 else "NOT FOUND")
for needle in ["dark", "underluminous", "mass of the companion", "less than 2"]:
    lines.append(f"ISLAM {needle}: {islam.lower().count(needle.lower())}")

claret = strip_html((ROOT / "arxiv" / "2107.10765.html").read_text(encoding="utf-8", errors="replace"))
m = re.search(r".{0,40}log k.{0,80}", claret)
lines.append("CLARET log k: " + (m.group(0) if m else "NONE"))
lines.append("CLARET abstract snippet: " + claret[claret.find("We have determined") : claret.find("We have determined") + 220])

# ADS API for missing papers whose HTML pages did not yield abstracts
queries = {
    "khaliullina": "bibcode:2025ARep...69..581K",
    "ruocco": "bibcode:2026RNAAS..10..226R",
    "chopard": "bibcode:2026RNAAS..10..323C",
    "kostov_tic": "bibcode:2024ApJ...974...25K",
    "mikolajewski": "bibcode:1999MNRAS.303..521M",
    "rappaport2024": "bibcode:2024A&A...686A..27R",
    "borkovits_ten": "bibcode:2025A&A...703A.153B",
}
if not TOKEN:
    lines.append("ADS_TOKEN missing")
else:
    for name, q in queries.items():
        try:
            data = ads(q, ROOT / "ads" / f"{name}_missing.json")
            docs = data.get("response", {}).get("docs", [])
            lines.append(f"\nADS {name} n={len(docs)}")
            for d in docs:
                lines.append(
                    f"{d.get('bibcode')} | {d.get('year')} | {d.get('pub')} {d.get('volume')} {d.get('page')} | {d.get('title')}"
                )
                lines.append("authors: " + "; ".join(d.get("author", [])[:8]))
                abs_ = d.get("abstract") or ""
                lines.append("abstract: " + abs_[:500])
        except Exception as exc:
            lines.append(f"ADS FAIL {name}: {exc}")

# citation abstracts from opened arXiv pages
for fname in [
    "mowlavi2023_abs.html",
    "rappaport2024_abs.html",
    "holgado2025_abs.html",
    "gibson2018_abs.html",
    "borkovits2026eight_abs.html",
    "carter2011_abs.html",
    "derekas2011_abs.html",
    "graczyk2003_abs.html",
    "gaia_dr4_abs.html",
    "czavalinga2023four_abs.html",
    "rappaport2023nine_abs.html",
    "borkovits2025ten_abs.html",
    "zasche2023_abs.html",
    "rappaport2022six_abs.html",
]:
    path = ROOT / "search" / fname
    if not path.exists():
        lines.append(f"MISSING FILE {fname}")
        continue
    raw = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'citation_abstract" content="([^"]+)"', raw)
    t = re.search(r'citation_title" content="([^"]+)"', raw)
    lines.append(f"\nARXIV {fname}")
    lines.append("title: " + (t.group(1) if t else "?"))
    lines.append("abstract: " + ((m.group(1)[:500]) if m else "NO ABSTRACT META"))

OUT.write_text("\n".join(lines), encoding="utf-8")
print("wrote", OUT, OUT.stat().st_size)
