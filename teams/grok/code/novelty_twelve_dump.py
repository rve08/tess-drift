"""Dump opened catalogue data rows for the twelve novelty stars."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_twelve"
TICS = [
    "353265013",
    "190498704",
    "45813458",
    "32304746",
    "144637761",
    "122501841",
    "390299306",
    "50492743",
    "278520683",
    "127011022",
    "187663930",
    "202664216",
]
PREFIXES = (
    "tic",
    "vsx",
    "asassn",
    "gcvs",
    "wds",
    "sb9",
    "atlas",
    "prsa",
    "k2026",
    "k2022tic",
    "kepler",
    "ogle",
    "tgv",
    "k2024",
    "rowan",
    "lamost",
    "wuma",
    "gaia_dr3",
    "gaia_veb",
    "i357",
    "czav",
)


def tsv_rows(path: Path) -> list[str]:
    if not path.exists():
        return ["MISSING"]
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return [text.splitlines()[0][:100]]
    rows = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    data = []
    started = False
    for ln in rows:
        if ln.startswith("-"):
            started = True
            continue
        if started:
            data.append(re.sub(r"\s+", " ", ln)[:240])
    return data or ["EMPTY"]


def simbad_bits(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    otype = re.search(r"Object type.*?</FONT>.*?<FONT[^>]*>([^<]+)", text, re.S)
    ids = re.findall(r">((?:TIC |Gaia DR3 |TYC |2MASS |ASAS|V\* |NAME |UCAC|WISE |GSC |HD |HIP |BD)[^<]{0,60})</A>", text)
    refs = re.findall(r"bibcode=([0-9A-Za-z.&]+)", text)
    otype_s = otype.group(1).strip() if otype else "?"
    return f"otype={otype_s} ids={ids[:12]} nrefs={len(set(refs))} refs={list(dict.fromkeys(refs))[:8]}"


def asassn_bits(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    names = re.findall(r">(ASASSN-V [^<]+)</a>", text)
    other = re.findall(r"<td>(ASAS [^<]+|TIC [^<]+)</td>", text)
    return f"names={names[:6]} other={other[:6]}"


def main() -> None:
    for tic in TICS:
        print(f"\n==== TIC {tic} ====")
        for prefix in PREFIXES:
            rows = tsv_rows(CACHE / "vizier" / f"{prefix}_{tic}.tsv")
            print(prefix, rows[:4])
        print("SIMBAD tic", simbad_bits(CACHE / "simbad" / f"harvard_tic_{tic}.html"))
        print("SIMBAD gaia", simbad_bits(CACHE / "simbad" / f"harvard_gaia_{tic}.html"))
        print("ASASSN live", asassn_bits(CACHE / "pages" / f"asassn_cone_{tic}.html"))
        ads = CACHE / "ads" / f"tic_{tic}.json"
        if ads.exists():
            rec = json.loads(ads.read_text(encoding="utf-8"))
            print("ADS tic", rec.get("numFound"), rec.get("error"))
        ads = CACHE / "ads" / f"gaia_{tic}.json"
        if ads.exists():
            rec = json.loads(ads.read_text(encoding="utf-8"))
            titles = [d.get("title") for d in rec.get("docs") or []][:4]
            print("ADS gaia", rec.get("numFound"), titles, rec.get("error"))
        ax = CACHE / "arxiv" / f"tic_{tic}.xml"
        if ax.exists():
            txt = ax.read_text(encoding="utf-8", errors="replace")
            print("arXiv", "FAIL" if txt.startswith("HTTP") else txt.count("<entry>"))


if __name__ == "__main__":
    main()
