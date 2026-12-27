"""Dump opened catalogue data rows for the novelty-ten stars."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_ten"
TICS = [
    "272082148",
    "63219967",
    "383190695",
    "419472072",
    "24077360",
    "288549085",
    "263306118",
    "243569925",
    "450338244",
    "26271720",
    "51172131",
    "77259751",
    "192818571",
    "429045307",
    "422252417",
    "20573436",
    "245131999",
    "210037094",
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
    "k2024tic",
    "kepler",
    "ogle",
    "tgv",
    "k2024",
    "rowan",
    "lamost",
    "wuma",
    "asas3",
    "ztf",
    "zasche",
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
            data.append(re.sub(r"\s+", " ", ln)[:260])
    return data or ["EMPTY"]


def simbad_bits(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    otype = re.search(r"Object type.*?</FONT>.*?<FONT[^>]*>([^<]+)", text, re.S)
    ids = re.findall(
        r">((?:TIC |Gaia DR3 |TYC |2MASS |ASAS|V\* |NAME |UCAC|WISE |GSC |HD |HIP |BD)[^<]{0,60})</A>",
        text,
    )
    refs = re.findall(r"bibcode=([0-9A-Za-z.&]+)", text)
    otype_s = otype.group(1).strip() if otype else "?"
    return f"otype={otype_s} ids={ids[:12]} nrefs={len(set(refs))} refs={list(dict.fromkeys(refs))[:8]}"


def asassn_bits(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    names = re.findall(r"ASASSN-V J[0-9.+-]+", text)
    return f"n={len(set(names))} names={list(dict.fromkeys(names))[:6]} size={len(text)}"


def gaia_rows(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.lstrip().startswith("{"):
        return text.splitlines()[0][:80]
    payload = json.loads(text)
    data = payload.get("data") or []
    return json.dumps(data)[:400]


def ads_bits(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        return rec["error"][:80]
    docs = rec.get("docs") or []
    bits = [f"{d.get('bibcode')} {(d.get('title') or '')[:70]}" for d in docs[:6]]
    return f"n={rec.get('numFound')} " + " | ".join(bits)


def arxiv_n(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    return f"entries={text.count('<entry>')}"


def main() -> None:
    stars = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
    print("STARS", json.dumps(stars, indent=2))
    print("\n=== GAIA TAP ===")
    for path in sorted((CACHE / "gaia").glob("*.json")):
        print(path.name, gaia_rows(path))
    print("\n=== GIANT CATALOGUES ===")
    for name in ("gaia_dr3_giant", "gaia_veb_giant", "i357_giant"):
        print(name, tsv_rows(CACHE / "vizier" / f"{name}.tsv"))
    print("SIMBAD giant", simbad_bits(CACHE / "simbad" / "harvard_gaia_giant.html"))
    print("ADS giant", ads_bits(CACHE / "ads" / "gaia_giant.json"))
    print("ARXIV giant", arxiv_n(CACHE / "arxiv" / "gaia_giant.xml"))
    for tic in TICS:
        print(f"\n=== TIC {tic} ===")
        for pref in PREFIXES:
            rows = tsv_rows(CACHE / "vizier" / f"{pref}_{tic}.tsv")
            if rows != ["EMPTY"] and rows != ["MISSING"]:
                print(pref, rows)
            elif rows == ["MISSING"]:
                print(pref, "MISSING")
        print("SIMBAD TIC", simbad_bits(CACHE / "simbad" / f"harvard_tic_{tic}.html"))
        print("SIMBAD GAIA", simbad_bits(CACHE / "simbad" / f"harvard_gaia_{tic}.html"))
        print("ASASSN live", asassn_bits(CACHE / "pages" / f"asassn_cone_{tic}.html"))
        print("ADS TIC", ads_bits(CACHE / "ads" / f"tic_{tic}.json"))
        print("ADS GAIA", ads_bits(CACHE / "ads" / f"gaia_{tic}.json"))
        print("ARXIV TIC", arxiv_n(CACHE / "arxiv" / f"tic_{tic}.xml"))
        print("ARXIV GAIA", arxiv_n(CACHE / "arxiv" / f"gaia_{tic}.xml"))
        vsx = CACHE / "vsx" / f"tic{tic}.json"
        if vsx.exists():
            head = vsx.read_text(encoding="utf-8", errors="replace")[:80]
            print("VSX API", head.replace("\n", " "))
    print("\n=== ADS LISTS ===")
    for name in ("dr4_triples_2026", "lamost_etv", "asassn_etv", "rg_fades"):
        print(name, ads_bits(CACHE / "ads" / f"{name}.json"))


if __name__ == "__main__":
    main()
