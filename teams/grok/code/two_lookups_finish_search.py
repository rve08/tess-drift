"""Finish remaining searches: TE papers, novelty names, Gaia DR3 retry."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".\teams\grok")
CACHE = ROOT / "cache" / "two_lookups"
OUT = CACHE / "finish_search.txt"
UA = {"User-Agent": "tess-drift-grok/62"}

TICS = [
    "396654438", "353151196", "322159738", "270848701", "170740143",
    "441738417", "170185718", "387107961", "176615103", "187261476",
    "430002604", "431878376",
]
GAIA = [
    "5786621090154074240", "4515264384911734016", "270031882460719360",
    "5329503318496519680", "2073575717651114752", "1655316649698547456",
    "2071793203160079488", "6439558201924841600", "3218288096622787712",
    "200346136869087616", "2179412645344498944", "5714116987015726464",
]


def names_from_md() -> list[str]:
    names = []
    for fn in ("novelty_twelve.md", "novelty_ten.md", "night_finds.md"):
        t = (ROOT / fn).read_text(encoding="utf-8")
        for line in t.splitlines():
            if line.startswith("Known names:"):
                rest = line[len("Known names:") :].strip().rstrip(".")
                for part in rest.split(","):
                    n = part.strip()
                    n = n.replace(" / ", " ").split(" SIMBAD")[0].strip()
                    if n:
                        names.append(n)
    # unique, skip very short
    out = []
    seen = set()
    for n in names:
        if n not in seen and len(n) >= 4:
            seen.add(n)
            out.append(n)
    return out


def canli_files():
    roots = [
        CACHE / "github" / "repo" / "quantavane-astronomy-records-main",
        CACHE / "zenodo" / "text",
        CACHE / "zenodo" / "files",
    ]
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            if p.suffix.lower() in {".zip", ".npz", ".png", ".jpg", ".jpeg", ".fits", ".pdf"}:
                continue
            try:
                yield str(p.relative_to(CACHE)), p.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue


def fetch_gaia() -> str:
    q = (
        "SELECT source_id, nss_solution_type, period, period_error "
        "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN "
        "(200346136869087616,2179412645344498944,5714116987015726464)"
    )
    url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}
    )
    dest = CACHE / "gaia" / "dr3_nss_retry_3b.json"
    req = urllib.request.Request(url, headers=UA)
    try:
        dest.write_bytes(urllib.request.urlopen(req, timeout=90).read())
        return dest.read_text(encoding="utf-8", errors="replace")[:800]
    except Exception as exc:
        dest.write_text(json.dumps({"error": str(exc)}), encoding="utf-8")
        return f"FAIL {exc}"


def main() -> None:
    lines = []
    # TE papers
    arxiv = CACHE / "arxiv"
    needles = TICS + GAIA + ["CD-62", "KOI-6125", "KIC 5039441", "DM Sge"]
    for p in sorted(arxiv.glob("*.html")):
        t = p.read_text(encoding="utf-8", errors="replace")
        hits = [n for n in needles if n in t]
        if hits:
            lines.append(f"TE {p.name} {hits}")
        else:
            lines.append(f"TE {p.name} none")

    # Canli novelty names
    files = list(canli_files())
    lines.append(f"CANLI_FILES {len(files)}")
    for name in names_from_md():
        hits = [path for path, t in files if name in t]
        if hits:
            lines.append(f"CANLI_HIT {name} {hits[:8]}")
        else:
            lines.append(f"CANLI_MISS {name}")

    # ExoFOP names
    for p in sorted((CACHE / "exofop").glob("*.json")):
        j = json.loads(p.read_text(encoding="utf-8"))
        lines.append(f"EXO {p.name} {j['basic_info'].get('star_names')} ra={j['coordinates'].get('ra')} dec={j['coordinates'].get('dec')}")

    # ASAS-SN snippets
    for p in sorted((CACHE / "asassn").glob("*.html")):
        t = p.read_text(encoding="utf-8", errors="replace")
        if "No Variables found" in t:
            lines.append(f"ASAS {p.name} none")
        else:
            # grab table-ish names
            names = re.findall(r"ASASSN-V J[0-9.+-]+", t)
            types = re.findall(r"<td>([A-Z]{1,6})</td>", t)
            lines.append(f"ASAS {p.name} names={names[:4]} types={types[:8]}")

    lines.append("GAIA_DR3_RETRY3 " + fetch_gaia().replace("\n", " ")[:500])
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT, "lines", len(lines))


if __name__ == "__main__":
    main()
