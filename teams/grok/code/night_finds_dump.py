"""Print data rows from night_finds VizieR, ADS, arXiv, and Gaia caches."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "night_finds"
TICS = [
    "450662599",
    "453535118",
    "349202681",
    "311730600",
    "115396972",
    "343482122",
    "386212252",
    "313490382",
    "136272989",
    "182835633",
    "155891372",
    "276984693",
    "108039145",
]


def data_rows(path: Path) -> list[str]:
    if not path.exists():
        return ["MISSING"]
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
        return [text.splitlines()[0][:80]]
    rows = []
    started = False
    for line in text.splitlines():
        if line.startswith("--------"):
            started = True
            continue
        if started and line.strip() and not line.startswith("#"):
            rows.append(line.strip())
    return rows or ["NO_DATA_ROWS"]


def ads_brief(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        return "ERROR " + rec["error"]
    titles = [f"{d.get('year')} {d.get('bibcode')} {d.get('title')}" for d in rec.get("docs") or []]
    return f"n={rec.get('numFound')} " + " | ".join(titles[:6])


def arxiv_brief(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return text.splitlines()[0][:80]
    n = text.count("<entry>")
    titles = []
    for part in text.split("<title>")[2:]:
        titles.append(part.split("</title>")[0].replace("\n", " ")[:90])
    return f"entries={n} " + " | ".join(titles[:4])


def gaia_rows(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.lstrip().startswith("{"):
        return text.splitlines()[0][:80]
    rec = json.loads(text)
    return json.dumps(rec.get("data"), ensure_ascii=True)


def main() -> None:
    print("GAIA DR3 NSS")
    for p in sorted((CACHE / "gaia").glob("dr3_nss_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR4 NSS")
    for p in sorted((CACHE / "gaia").glob("dr4_nss_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR3 EB")
    for p in sorted((CACHE / "gaia").glob("dr3_eb_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR4 EB")
    for p in sorted((CACHE / "gaia").glob("dr4_eb_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR3 CLASS")
    for p in sorted((CACHE / "gaia").glob("dr3_class_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR4 ACC")
    for p in sorted((CACHE / "gaia").glob("dr4_acc_*.json")):
        print(p.name, gaia_rows(p))
    print("GAIA DR4 NLS")
    for p in sorted((CACHE / "gaia").glob("dr4_nls_*.json")):
        print(p.name, gaia_rows(p))

    kinds = [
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
        "gaia_veb",
        "i357",
        "czav",
        "asas3",
        "ztf",
        "zasche",
        "rowan",
        "lamost",
        "wuma",
        "kepler",
        "ogle",
        "tgv",
        "k2024",
    ]
    for tic in TICS:
        print("=" * 60)
        print("TIC", tic)
        for kind in kinds:
            rows = data_rows(CACHE / "vizier" / f"{kind}_{tic}.tsv")
            print(kind, " :: ", " || ".join(rows[:4]))
        print("ADS TIC", ads_brief(CACHE / "ads" / f"tic_{tic}.json"))
        print("ADS GAIA", ads_brief(CACHE / "ads" / f"gaia_{tic}.json"))
        print("ARXIV TIC", arxiv_brief(CACHE / "arxiv" / f"tic_{tic}.xml"))
        print("ARXIV GAIA", arxiv_brief(CACHE / "arxiv" / f"gaia_{tic}.xml"))
        z = CACHE / "zenodo" / f"tic_{tic}.json"
        if z.exists():
            try:
                rec = json.loads(z.read_text(encoding="utf-8"))
                hits = rec.get("hits", {}).get("hits", [])
                print("ZENODO", rec.get("hits", {}).get("total"), [h.get("metadata", {}).get("title") for h in hits[:5]])
            except Exception as exc:  # noqa: BLE001
                print("ZENODO FAIL", type(exc).__name__)
        else:
            print("ZENODO MISSING")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
