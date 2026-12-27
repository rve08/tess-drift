"""Remaining quote extracts for 74-grok-a-references."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\references")
OUT = CACHE / "more_quotes.txt"


def strip(text: str) -> str:
    text = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", text)
    text = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", text)
    text = re.sub(r"(?is)<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text)


def hits(text: str, needle: str, n: int = 3, window: int = 200) -> list[str]:
    out = []
    low = text.lower()
    start = 0
    while len(out) < n:
        i = low.find(needle.lower(), start)
        if i < 0:
            break
        a = max(0, i - 50)
        b = min(len(text), i + len(needle) + window)
        out.append(text[a:b].strip())
        start = i + len(needle)
    return out


def main() -> None:
    lines = []
    mk = CACHE / "journal" / "galaxies_mkrtichian.html"
    raw = mk.read_text(encoding="utf-8", errors="replace")
    names = re.findall(r'itemprop="name">([^<]+)', raw)
    lines.append("MKRTICHIAN AUTHORS: " + "; ".join(names))
    text = strip(raw)
    lines.append("MKRTICHIAN HEAD: " + text[:500])
    for needle in ["V548", "Cyg", "Galaxies 2022", "10, 97", "2022, 10, 97"]:
        found = hits(text, needle)
        lines.append(f"MK {needle}: {found}")

    for rel, needles in {
        "journal/aj_zhu.html": ["5.5", "third light", "additional stellar", "V548"],
        "journal/aj_yang.html": ["third", "companion", "light-time", "V548"],
        "arxiv/2612.30798.html": ["5593826360487373696", "refuted", "luminous giant", "four million"],
        "arxiv/2612.32025.html": ["2102510053312028928", "Table 3", "amplitude"],
        "arxiv/2402.01486.html": ["W UMa desert", "empty domain"],
        "arxiv/2107.10765.html": ["27 double-lined", "observed values", "agree"],
        "arxiv/1310.2241.html": ["ASAS-SN is a long-term"],
        "arxiv/1706.07060.html": ["Light Curve Server", "ASAS-SN"],
        "arxiv/2011.06459.html": ["Quick-Look Pipeline", "QLP", "10 Million"],
        "journal/universe_borkovits.html": ["168 triple", "Universe"],
        "arxiv/2604.04004_abs.html": ["168"],
        "arxiv/1510.08272_abs.html": ["222"],
        "arxiv/1306.0512_abs.html": ["third-body", "candidate"],
        "arxiv/2612.30798_abs.html": ["four million"],
        "arxiv/2612.32025_abs.html": ["1,668"],
        "arxiv/2502.09480_abs.html": ["Kepler"],
    }.items():
        path = CACHE / rel
        lines.append(f"\n===== {rel} exists={path.exists()} =====")
        if not path.exists():
            continue
        t = strip(path.read_text(encoding="utf-8", errors="replace"))
        lines.append(t[:350])
        for needle in needles:
            lines.append(f"-- {needle}: {hits(t, needle)}")

    # ADS remaining
    for name in [
        "pulsating_third.json",
        "Liakos_ETV.json",
        "period_wrong_DR3.json",
        "Zasche_triply.json",
        "Carter_KOI126.json",
        "Derekas_triply.json",
        "Borkovits_triply_list.json",
        "PHOEBE2016.json",
        "Mowlavi_DR3_EB.json",
        "V548_timing.json",
        "Rappaport_triply_contact.json",
    ]:
        path = CACHE / "ads" / name
        data = json.loads(path.read_text(encoding="utf-8"))
        docs = data.get("response", {}).get("docs", [])
        lines.append(f"\nADS {name}: {data.get('response', {}).get('numFound')} hits")
        for doc in docs[:8]:
            authors = doc.get("author") or []
            lines.append(
                f"  {doc.get('bibcode')} | {(doc.get('title') or [''])[0]} | {'; '.join(authors[:3])}"
            )

    # Canli PDF size
    pdf = CACHE / "zenodo" / "canli_pdf"
    lines.append(f"\nCANLI PDF exists={pdf.exists()} size={pdf.stat().st_size if pdf.exists() else 0}")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
