"""Summarize opened novelty-twelve cache files."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_twelve"


def tsv_rows(path: Path) -> list[str]:
    if not path.exists():
        return ["MISSING"]
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return [text.splitlines()[0][:80]]
    rows = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    data = []
    started = False
    for ln in rows:
        if ln.startswith("-"):
            started = True
            continue
        if started:
            data.append(ln[:220])
    return data or ["EMPTY"]


def gaia_data(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("{") and not text.startswith("["):
        return text[:80]
    try:
        payload = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        return type(exc).__name__
    data = payload.get("data") if isinstance(payload, dict) else payload
    return json.dumps(data)[:400]


def ads_n(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        return "ERR " + rec["error"][:80]
    titles = [d.get("title") for d in rec.get("docs") or []][:3]
    return f"n={rec.get('numFound')} {titles}"


def main() -> None:
    stars = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
    print("STARS", len(stars))
    for s in stars:
        print("STAR", s)
    print("\n== GAIA ==")
    for p in sorted((CACHE / "gaia").glob("*.json")):
        print(p.name, gaia_data(p))
    print("\n== CATALOGUES ==")
    for s in stars:
        tic = s["tic"]
        print(f"\n-- TIC {tic} --")
        for prefix in (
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
        ):
            rows = tsv_rows(CACHE / "vizier" / f"{prefix}_{tic}.tsv")
            print(prefix, rows[:3])
        print("ADS tic", ads_n(CACHE / "ads" / f"tic_{tic}.json"))
        print("ADS gaia", ads_n(CACHE / "ads" / f"gaia_{tic}.json"))
        ax = CACHE / "arxiv" / f"tic_{tic}.xml"
        if ax.exists():
            txt = ax.read_text(encoding="utf-8", errors="replace")
            print("arXiv", "FAIL" if txt.startswith("HTTP") else txt.count("<entry>"), "entries")
        sim = CACHE / "simbad" / f"tic_{tic}.txt"
        if sim.exists():
            print("SIMBAD", sim.read_text(encoding="utf-8", errors="replace")[:80].replace("\n", " "))


if __name__ == "__main__":
    main()
