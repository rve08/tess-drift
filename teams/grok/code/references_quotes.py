"""Strip HTML and pull short quotes for 74-grok-a-references."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\references")
OUT = CACHE / "quotes.txt"


def strip(text: str) -> str:
    text = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", text)
    text = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", text)
    text = re.sub(r"(?is)<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text


def find(text: str, needle: str, window: int = 180) -> list[str]:
    hits = []
    low = text.lower()
    n = needle.lower()
    start = 0
    while True:
        i = low.find(n, start)
        if i < 0:
            break
        a = max(0, i - 40)
        b = min(len(text), i + len(needle) + window)
        hits.append(text[a:b].strip())
        start = i + len(needle)
        if len(hits) >= 4:
            break
    return hits


QUERIES = {
    "arxiv/1510.08272.html": ["222", "hierarchical triple", "eclipse timing"],
    "arxiv/1306.0512.html": ["three-body", "candidate", "eclipse times"],
    "arxiv/1903.00674.html": ["OGLE", "hierarchical triple", "candidates"],
    "arxiv/2110.02391.html": ["short periodic", "OGLE", "triple"],
    "arxiv/2402.01486.html": ["desert", "40", "150", "W UMa", "264218477"],
    "arxiv/2502.09480.html": ["W UMa desert", "5039441", "third-body eclipse"],
    "arxiv/2604.04004.html": ["TESS", "period variations", "northern"],
    "arxiv/2609.25332.html": ["contact binary", "do not know of any"],
    "arxiv/2612.30798.html": ["four million", "150085705", "eclipsing"],
    "arxiv/2612.32025.html": ["1,668", "within 10%", "158631654", "Kepler"],
    "arxiv/2608.13269.html": ["CH Ind", "SW CMa", "sufficient", "tides"],
    "arxiv/2512.07934.html": ["27 candidate", "k2", "0.01", "circumbinary"],
    "arxiv/2107.10765.html": ["internal structure", "apsidal", "k2", "observed"],
    "arxiv/2202.05790.html": ["ninety-seven", "97", "quadruple"],
    "arxiv/2309.14200.html": ["101", "quadruple"],
    "arxiv/2212.02903.html": ["331549024", "compact hierarchical"],
    "arxiv/2006.16951.html": ["PHOEBE", "inverse problem"],
    "arxiv/1902.01932.html": ["Zwicky Transient Facility", "survey"],
    "arxiv/1406.0151.html": ["Transiting Exoplanet Survey Satellite", "TESS"],
    "arxiv/1310.2241.html": ["ASAS-SN", "All-Sky Automated Survey"],
    "arxiv/1706.07060.html": ["Light Curve Server", "ASAS-SN"],
    "arxiv/2011.06459.html": ["10 Million", "QLP", "Full Frame"],
    "journal/aj_zhu.html": ["5.5", "third", "V548", "light travel"],
    "journal/aj_yang.html": ["third", "V548", "companion", "light"],
    "journal/galaxies_mkrtichian.html": ["V548", "mass", "pulsat", "accret"],
    "journal/universe_borkovits.html": ["TESS", "period"],
    "journal/pasp_bellm.html": ["Zwicky Transient Facility"],
    "journal/jatis_ricker.html": ["TESS", "Transiting Exoplanet"],
    "journal/rnaas_huang.html": ["10 Million", "TESS"],
    "arxiv/astro-ph_0210283.html": ["ASAS", "southern"],
}


def ads_brief(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return f"{path.name}: {exc}"
    docs = data.get("response", {}).get("docs", [])
    if not docs:
        return f"{path.name}: 0 hits"
    lines = [f"{path.name}: {len(docs)} hits"]
    for doc in docs[:8]:
        authors = doc.get("author") or []
        lines.append(
            f"  {doc.get('bibcode')} | {doc.get('year')} | {doc.get('pub')} {doc.get('volume')} {doc.get('page')} | {'; '.join(authors[:4])} | {(doc.get('title') or [''])[0]}"
        )
    return "\n".join(lines)


def main() -> None:
    chunks = []
    for rel, needles in QUERIES.items():
        path = CACHE / rel
        chunks.append(f"\n===== {rel} exists={path.exists()} size={path.stat().st_size if path.exists() else 0} =====")
        if not path.exists():
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        if raw.startswith("{") and "error" in raw[:200]:
            chunks.append(raw[:300])
            continue
        text = strip(raw)
        chunks.append(text[:400])
        for needle in needles:
            hits = find(text, needle)
            chunks.append(f"-- {needle}: {len(hits)} shown")
            for hit in hits:
                chunks.append("   " + hit)
    chunks.append("\n===== ADS missing-paper searches =====")
    for name in [
        "triply_eclipsing.json",
        "wrong_period_gaia.json",
        "tertiary_pulsator.json",
        "disc_eclipse.json",
        "Rappaport_triply_contact.json",
        "Islam_158631654.json",
        "V548_timing.json",
        "Mkrtichian_V548.json",
        "Zasche_triply.json",
        "Derekas_triply.json",
        "Carter_KOI126.json",
        "Borkovits_triply_list.json",
        "GaiaDR4.json",
        "PHOEBE2016.json",
        "period_wrong_DR3.json",
        "pulsating_third.json",
        "Liakos_ETV.json",
        "epsilon_Aur.json",
        "EE_Cep.json",
        "KH_15D.json",
        "V401_Cyg_or_disc.json",
        "Mowlavi_DR3_EB.json",
        "Mkrtichian2022.json",
    ]:
        chunks.append(ads_brief(CACHE / "ads" / name))
    OUT.write_text("\n".join(chunks), encoding="utf-8")
    print(OUT, "chars", OUT.stat().st_size)


if __name__ == "__main__":
    main()
