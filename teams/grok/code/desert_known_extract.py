"""Extract opened names, catalogue rows, and paper hits for job 70."""
from __future__ import annotations

import json
import re
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
OUT = CACHE / "extract_summary.json"

STARS = [
    "207496306",
    "141621375",
    "331549024",
    "144767136",
    "137752520",
    "365680941",
    "462488564",
    "264218477",
    "307047854",
    "267897033",
]
GAIA = [
    "1431129011933593088",
    "4650148760537753728",
    "2223170012666814720",
    "6152991421224406784",
    "844975377436992896",
    "2169977701707489024",
    "5258459615928600704",
    "2248715619148751360",
    "5911275369098430976",
    "5493098592736312448",
]


def read(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def vizier_rows(path: Path) -> dict:
    text = read(path)
    if not text:
        return {"exists": False}
    err = None
    m = re.search(r"#INFO Error=(.*)", text)
    if m:
        err = m.group(1).strip()
    title = None
    m = re.search(r"#Title: (.*)", text)
    if m:
        title = m.group(1).strip()
    rows = []
    started = False
    for line in text.splitlines():
        if line.startswith("----------------"):
            started = True
            continue
        if started and line.strip() and not line.startswith("#") and not line.startswith("-"):
            if not line.strip().startswith("Name") and "GaiaDR3" not in line and not line.startswith("ID "):
                rows.append(line.strip())
    return {"exists": True, "error": err, "title": title, "n_rows": len(rows), "rows": rows[:8]}


def simbad_info(path: Path) -> dict:
    text = read(path)
    if not text:
        return {"exists": False}
    if text.startswith("{"):
        return {"exists": True, "error": text[:200]}
    ident = None
    otype = None
    names = []
    bibs = []
    for line in text.splitlines():
        if line.startswith("Identifier"):
            ident = line
        if line.startswith("Object type"):
            otype = line
        if "Identifiers" in line or line.startswith("   "):
            pass
    # SIMBAD ASCII identifiers block
    grab = False
    for line in text.splitlines():
        if line.startswith("Identifiers"):
            grab = True
            continue
        if grab:
            if not line.strip() or line.startswith("Coordinates") or line.startswith("bibcode"):
                grab = False
            else:
                names.extend([p.strip() for p in line.split("|") if p.strip()])
        if re.match(r"\d{4}[A-Za-z.&]+", line.strip()):
            bibs.append(line.strip()[:80])
    return {
        "exists": True,
        "ident": ident,
        "otype": otype,
        "names": names[:30],
        "n_bib": len(bibs),
        "bibs": bibs[:25],
        "not_found": "Identifier not found" in text,
    }


def ads_docs(path: Path) -> dict:
    text = read(path)
    if not text:
        return {"exists": False}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"exists": True, "error": text[:200]}
    if "error" in data and "response" not in data:
        return {"exists": True, "error": data.get("error")}
    resp = data.get("response", {})
    docs = []
    for d in resp.get("docs", []):
        docs.append(
            {
                "bibcode": d.get("bibcode"),
                "year": d.get("year"),
                "title": (d.get("title") or [""])[0],
                "author0": (d.get("author") or [""])[0],
            }
        )
    return {"exists": True, "numFound": resp.get("numFound"), "docs": docs}


def gaia_json(path: Path) -> dict:
    text = read(path)
    if not text:
        return {"exists": False}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"exists": True, "error": text[:200]}
    if "error" in data and "data" not in data:
        return {"exists": True, "error": data.get("error")}
    return {"exists": True, "data": data.get("data")}


def asassn_html(path: Path) -> dict:
    text = read(path)
    if not text:
        return {"exists": False}
    names = re.findall(r">((?:ASASSN-V|VSX)[^<]+)<", text)
    none = "No Variables found" in text
    return {"exists": True, "none": none, "names": names, "bytes": path.stat().st_size}


def vsx(path: Path) -> dict:
    return vizier_rows(path)


def main() -> None:
    stars = {}
    for tic in STARS:
        rec = {
            "simbad_tic": simbad_info(CACHE / "simbad" / f"tic_{tic}.txt"),
            "simbad_gaia": simbad_info(CACHE / "simbad" / f"gaia_{tic}.txt"),
            "vsx": vsx(CACHE / "vizier" / f"vsx_{tic}.txt"),
            "asassn": asassn_html(CACHE / "asassn" / f"cone_{tic}.html"),
            "vizier": {},
        }
        for tag in ("czavalinga", "mowlavi_eb", "borkovits2016", "zasche2022", "mitnyan_try", "chen_ztf"):
            rec["vizier"][tag] = vizier_rows(CACHE / "vizier" / f"{tag}_{tic}.txt")
        stars[tic] = rec

    gaia = {}
    for i in range(4):
        gaia[f"dr4_nss_{i}"] = gaia_json(CACHE / "gaia" / f"dr4_nss_{i}.json")
        gaia[f"dr3_nss_{i}"] = gaia_json(CACHE / "gaia" / f"dr3_nss_{i}.json")
        gaia[f"dr4_eb_{i}"] = gaia_json(CACHE / "gaia" / f"dr4_eb_{i}.json")
        gaia[f"dr4_source_{i}"] = gaia_json(CACHE / "gaia" / f"dr4_source_{i}.json")

    ads = {}
    for p in sorted((CACHE / "ads").glob("*.json")):
        ads[p.name] = ads_docs(p)

    papers = {}
    needles = STARS + GAIA
    for p in sorted((CACHE / "papers").glob("*")):
        if p.suffix.lower() in {".pdf"}:
            papers[p.name] = {"bytes": p.stat().st_size, "binary": True}
            continue
        text = read(p)
        hits = [n for n in needles if n in text]
        papers[p.name] = {"bytes": p.stat().st_size, "hits": hits, "head": text[:120].replace("\n", " ")}

    islam_hits = []
    root = CACHE / "zenodo" / "islam" / "extract"
    if root.exists():
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".csv", ".md", ".tex", ".txt", ".json"}:
                text = read(p)
                found = [n for n in needles if n in text]
                if found:
                    islam_hits.append({"file": str(p.relative_to(root)), "ids": found})

    canli_hits = []
    canli_root = Path(r".\teams\grok\cache\two_lookups\github\repo")
    if canli_root.exists():
        for p in canli_root.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt", ".csv", ".json", ".py", ".html"}:
                try:
                    text = p.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                found = [n for n in needles if n in text]
                if found:
                    canli_hits.append({"file": str(p), "ids": found})

    summary = {
        "stars": stars,
        "gaia": gaia,
        "ads": ads,
        "papers": papers,
        "islam_hits": islam_hits,
        "canli_hits": canli_hits,
    }
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"wrote {OUT} stars={len(stars)} islam_hits={len(islam_hits)} canli_hits={len(canli_hits)}")


if __name__ == "__main__":
    main()
