"""Retry SIMBAD Harvard, remaining arXiv searches, and Gaia DR3 NSS dump."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups")
OUT = CACHE / "retry.txt"
UA = {"User-Agent": "tess-drift-grok/62"}


def fetch(url: str, dest: Path, timeout: int = 45) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return f"OK {dest.stat().st_size} {dest.name}"
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return f"FAIL {exc} {dest.name}"


def main() -> None:
    lines: list[str] = []
    sim = CACHE / "simbad_harvard"
    for ident, fname in [
        ("TIC 396654438", "tic_396654438.txt"),
        ("TIC 170185718", "tic_170185718.txt"),
        ("TIC 441738417", "tic_441738417.txt"),
        ("TIC 387107961", "tic_387107961.txt"),
        ("CD-62 1257", "cd62.txt"),
        ("KIC 5039441", "kic_5039441.txt"),
        ("TIC 176615103", "tic_176615103.txt"),
        ("TIC 187261476", "tic_187261476.txt"),
        ("TIC 430002604", "tic_430002604.txt"),
        ("TIC 431878376", "tic_431878376.txt"),
        ("TIC 170740143", "tic_170740143.txt"),
        ("DM Sge", "dm_sge.txt"),
        ("KIC 1472024", "kic_1472024.txt"),
    ]:
        url = "https://simbad.cfa.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": ident, "output.format": "ASCII"}
        )
        msg = fetch(url, sim / fname)
        print(msg, flush=True)
        lines.append("SIMBAD " + msg)
        time.sleep(0.2)

    arx = CACHE / "arxiv"
    for q, fname in [
        ("all:170185718", "search_tic_170185718.xml"),
        ("all:176615103", "search_tic_176615103.xml"),
        ("all:187261476", "search_tic_187261476.xml"),
        ("all:430002604", "search_tic_430002604.xml"),
        ("all:431878376", "search_tic_431878376.xml"),
        ("all:170740143", "search_tic_170740143.xml"),
        ("all:353151196", "search_tic_353151196.xml"),
        ('all:"CD-62 1257"', "search_cd62.xml"),
        ("all:1472024", "search_kic_1472024.xml"),
        ("all:5786621090154074240", "search_gaia_396b.xml"),
    ]:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": 0, "max_results": 10}
        )
        dest = arx / fname
        msg = fetch(url, dest, timeout=60)
        n = 0
        if dest.exists() and dest.stat().st_size > 50:
            n = dest.read_text(encoding="utf-8", errors="replace").count("<entry>")
        print(f"ARXIV {msg} entries={n}", flush=True)
        lines.append(f"ARXIV {msg} entries={n}")
        time.sleep(0.3)

    # VizieR Harvard VSX cones for the seven (d) stars and 396654438
    coords = {
        "396654438": ("214.68442258758299", "-77.531611945299801"),
        "170185718": None,
        "441738417": None,
        "387107961": None,
        "176615103": None,
        "187261476": None,
        "430002604": None,
        "431878376": None,
        "170740143": None,
    }
    for tic in list(coords):
        obj = json.loads((CACHE / "exofop" / f"tic_{tic}.json").read_text(encoding="utf-8"))
        coords[tic] = (obj["coordinates"]["ra"], obj["coordinates"]["dec"])
    viz = CACHE / "vizier_harvard"
    for tic, (ra, dec) in coords.items():
        url = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?" + urllib.parse.urlencode(
            {
                "-source": "B/vsx/vsx",
                "-c": f"{ra} {dec}",
                "-c.rs": "30",
                "-out.max": "20",
            }
        )
        msg = fetch(url, viz / f"vsx_{tic}.tsv")
        print("VIZ " + msg, flush=True)
        lines.append("VIZ " + msg)
        time.sleep(0.15)

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}", flush=True)


if __name__ == "__main__":
    main()
