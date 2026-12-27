"""Extract opened evidence for two_lookups.md. No new downloads."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(r".\teams\grok")
CACHE = ROOT / "cache" / "two_lookups"
OUT = CACHE / "extract.txt"


def load(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def gaia_rows(p: Path) -> str:
    if not p.exists():
        return f"MISSING {p.name}"
    t = load(p)
    if '"error"' in t[:200]:
        return t[:300]
    try:
        j = json.loads(t)
        return json.dumps(j.get("data", j), ensure_ascii=False)
    except Exception:
        return t[:400]


def main() -> None:
    lines: list[str] = []

    # Gaia
    gaia = CACHE / "gaia"
    for p in sorted(gaia.glob("*.json")):
        lines.append(f"GAIA {p.name} {gaia_rows(p)}")

    # ExoFOP names
    exo = CACHE / "exofop"
    for p in sorted(exo.glob("*.json")):
        try:
            j = json.loads(load(p))
        except Exception:
            lines.append(f"EXO {p.name} PARSEFAIL")
            continue
        names = []
        for key in ("ticid", "tid", "gaia", "gaiaid", "ra", "dec", "tmag", "vmag"):
            if key in j:
                names.append(f"{key}={j[key]}")
        # common nested
        for k, v in j.items():
            if isinstance(v, (str, int, float)) and k.lower() in {
                "ticid", "tid", "gaia", "gaiaid", "ra", "dec", "tmag", "vmag",
                "twomass", "twomass_id", "hip", "hd", "tyc",
            }:
                names.append(f"{k}={v}")
        aliases = j.get("aliases") or j.get("Alias") or j.get("names")
        lines.append(f"EXO {p.name} keys={list(j)[:40]} aliases={aliases} extra={names[:20]}")

    # VSX original CFA
    viz = CACHE / "vizier"
    for p in sorted(viz.glob("vsx*.tsv")) + sorted(viz.glob("vsx*.txt")):
        lines.append(f"VSXFILE {p.name} bytes={p.stat().st_size}")
        lines.append(load(p)[:800].replace("\n", " | "))

    # ADS
    ads = CACHE / "ads"
    for p in sorted(ads.glob("*.json")):
        try:
            j = json.loads(load(p))
            n = j.get("response", {}).get("numFound")
            docs = j.get("response", {}).get("docs", [])
            titles = [d.get("bibcode") for d in docs[:8]]
            lines.append(f"ADS {p.name} n={n} {titles}")
        except Exception:
            lines.append(f"ADS {p.name} {load(p)[:200]}")

    # SIMBAD Harvard
    sim = CACHE / "simbad_harvard"
    if sim.exists():
        for p in sorted(sim.glob("*")):
            t = load(p)
            lines.append(f"SIMBAD {p.name} bytes={p.stat().st_size}")
            # keep identifier lines
            for line in t.splitlines():
                if any(s in line.lower() for s in ("identifier", "otype", "bibcode", "not found", "tic", "kic", "hd ", "cd-", "dm ", "tyc", "koi")):
                    lines.append("  " + line[:200])

    # ASAS-SN
    asa = CACHE / "asassn"
    if asa.exists():
        for p in sorted(asa.glob("*.html")):
            t = load(p)
            m = re.search(r"No Variables found|ASASSN-V [^<]+", t)
            lines.append(f"ASASSN {p.name} {m.group(0) if m else 'no match'} bytes={p.stat().st_size}")

    # Zenodo titles
    zen = CACHE / "zenodo"
    for p in sorted(zen.glob("record_*.json")):
        try:
            j = json.loads(load(p))
            md = j.get("metadata", {})
            lines.append(
                f"ZENODO {p.stem} title={md.get('title')} creators={[c.get('name') for c in md.get('creators', [])]} files={[f.get('key') for f in j.get('files', [])]}"
            )
        except Exception as exc:
            lines.append(f"ZENODO {p.name} FAIL {exc}")

    # Mitnyan footnote k
    mit = load(CACHE / "arxiv" / "2402.01486.html")
    m = re.search(r"<sup[^>]*>k</sup>:[^<]{0,80}|footnote k[^<]{0,80}|Third-body eclipses", mit)
    lines.append("MITNYAN_K " + (m.group(0) if m else "none"))
    # table 6 notes snippet
    i = mit.find("Third-body eclipses")
    lines.append("MITNYAN_TBE " + mit[i - 80 : i + 80].replace("\n", " ") if i >= 0 else "none")

    # Borkovits 2604 table 1 notes
    b26 = load(CACHE / "arxiv" / "2604.04004.html")
    i = b26.find("441738417")
    lines.append("B26_ROW " + re.sub("<[^>]+>", " ", b26[i : i + 900])[:500])
    i = b26.find("third body eclipses")
    # find notes of table 1
    i = b26.find("S2.T1.3")
    lines.append("B26_T1NOTES " + re.sub("<[^>]+>", "", b26[i : i + 2500])[:1500])

    # Moharana table 4 CD62
    moh = load(CACHE / "arxiv" / "2405.12136.html")
    i = moh.find("CD-62 1257")
    lines.append("MOH " + re.sub("<[^>]+>", " ", moh[i : i + 400])[:300])

    # ExoFOP 396
    p396 = list(exo.glob("*396654438*"))
    if p396:
        lines.append("EXO396 " + load(p396[0])[:1500])

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT, "lines", len(lines))


if __name__ == "__main__":
    main()
