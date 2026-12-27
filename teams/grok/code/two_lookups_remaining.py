"""Remaining 62-grok-a lookups: Canli zips, Gaia dump, ExoFOP names, catalogue retries."""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "two_lookups"
OUT = CACHE / "remaining.txt"
UA = {"User-Agent": "tess-drift-grok/62"}

JOB_TICS = [
    "396654438",
    "353151196",
    "322159738",
    "270848701",
    "170740143",
    "441738417",
    "170185718",
    "387107961",
    "176615103",
    "187261476",
    "430002604",
    "431878376",
]
NOVELTY_TICS = [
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
    "150085705",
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
NAMES = [
    "DM Sge",
    "DMSge",
    "HD 230988",
    "HD230988",
    "BD+18 4005",
    "KIC 5039441",
    "KIC5039441",
    "KID 05039441",
    "CD-62 1257",
    "CD-62  1257",
    "CD62 1257",
    "GSC 04427-01152",
    "WISE J195215.3+370005",
    "ASAS J185538-6228.9",
    "KID 05039441",
]
GAIA_IDS = [
    "5786621090154074240",
    "4515264384911734016",
    "270031882460719360",
    "5329503318496519680",
    "2073575717651114752",
    "1655316649698547456",
    "2071793203160079488",
    "6439558201924841600",
    "3218288096622787712",
    "200346136869087616",
    "2179412645344498944",
    "5714116987015726464",
]
NEEDLES = JOB_TICS + NOVELTY_TICS + NAMES + GAIA_IDS
TEXT_EXT = {".txt", ".csv", ".json", ".md", ".py", ".tex", ".tsv", ".xml", ".html", ".log", ".yml", ".yaml", ".cff"}


def fetch(url: str, dest: Path, timeout: int = 90) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return f"OK {dest.stat().st_size} {url}"
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return f"FAIL {exc} {url}"


def tap(query: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    req = urllib.request.Request(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        data=data,
        headers={**UA, "Content-Type": "application/x-www-form-urlencoded"},
    )
    last = ""
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                dest.write_bytes(resp.read())
            return f"OK {dest.name}"
        except Exception as exc:
            last = str(exc)
            time.sleep(2 + i)
    dest.write_text(json.dumps({"query": query, "error": last}), encoding="utf-8")
    return f"FAIL {last} {dest.name}"


def gaia_rows(path: Path) -> list:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if "error" in obj:
        return [("ERROR", obj.get("error"))]
    return obj.get("data") or []


def word_hit(text: str, needle: str) -> bool:
    if needle.isdigit() or (needle.replace(".", "").isdigit()):
        return re.search(rf"(?<!\d){re.escape(needle)}(?!\d)", text) is not None
    return needle.lower() in text.lower()


def search_bytes(data: bytes, label: str, lines: list[str]) -> None:
    try:
        text = data.decode("utf-8", errors="replace")
    except Exception:
        return
    for needle in NEEDLES:
        if word_hit(text, needle):
            idx = text.find(needle)
            if idx < 0:
                idx = text.lower().find(needle.lower())
            snippet = text[max(0, idx - 80) : idx + 120].replace("\n", " ")
            lines.append(f"HIT {label} :: {needle} :: {snippet}")


def search_zip(path: Path, lines: list[str]) -> None:
    try:
        zf = zipfile.ZipFile(path)
    except Exception as exc:
        lines.append(f"ZIP FAIL {path.name}: {exc}")
        return
    n_text = 0
    n_skip = 0
    for info in zf.infolist():
        name = info.filename
        if name.endswith("/"):
            continue
        ext = Path(name).suffix.lower()
        if ext not in TEXT_EXT and ext not in {".pdf"}:
            n_skip += 1
            continue
        if info.file_size > 20_000_000:
            lines.append(f"ZIP SKIP large {path.name}:{name} {info.file_size}")
            continue
        try:
            data = zf.read(info)
        except Exception as exc:
            lines.append(f"ZIP READ FAIL {path.name}:{name}: {exc}")
            continue
        if ext == ".pdf":
            # PDF bytes: search raw latin-1 for digit IDs; text extract is later if needed
            search_bytes(data, f"zip:{path.name}:{name}", lines)
        else:
            n_text += 1
            search_bytes(data, f"zip:{path.name}:{name}", lines)
    lines.append(f"ZIP {path.name} textish={n_text} skipped_other={n_skip} members={len(zf.infolist())}")


def main() -> None:
    lines: list[str] = []

    # Gaia dump
    for path in sorted((CACHE / "gaia").glob("*.json")):
        rows = gaia_rows(path)
        lines.append(f"GAIA {path.name} n={len(rows)}")
        for row in rows:
            lines.append(f"  {row}")

    # ExoFOP names
    for tic in JOB_TICS:
        path = CACHE / "exofop" / f"tic_{tic}.json"
        obj = json.loads(path.read_text(encoding="utf-8"))
        info = obj.get("basic_info") or {}
        coords = obj.get("coordinates") or {}
        lines.append(
            f"EXOFOP {tic} names={info.get('star_names')} ra={coords.get('ra')} dec={coords.get('dec')}"
        )

    # arXiv search xml counts
    for path in sorted((CACHE / "arxiv").glob("search_*.xml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        n = text.count("<entry>")
        lines.append(f"ARXIV {path.name} entries={n} bytes={path.stat().st_size}")

    # remaining TE HTML grep
    needles_te = JOB_TICS + ["5039441", "5786621090154074240", "DM Sge", "CD-62"]
    for path in sorted((CACHE / "arxiv").glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [n for n in needles_te if n in text]
        lines.append(f"TEHTML {path.name} bytes={path.stat().st_size} hits={hits}")

    # Canli zip search
    zip_dir = CACHE / "zenodo" / "files"
    for path in sorted(zip_dir.glob("*.zip")):
        search_zip(path, lines)

    # GitHub Canli zip if present
    gh_zip = CACHE / "github"
    for path in sorted(gh_zip.glob("*.zip")):
        search_zip(path, lines)

    # Remaining Gaia DR3 retries for stars that still lack a successful DR3 NSS file covering them
    # Batch remaining DR3 NSS for the 12 Gaia ids, 3 at a time
    for i in range(0, len(GAIA_IDS), 3):
        batch = GAIA_IDS[i : i + 3]
        dest = CACHE / "gaia" / f"dr3_nss_retry_{i // 3}.json"
        q = (
            "SELECT source_id, nss_solution_type, period, period_error "
            "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ("
            + ",".join(batch)
            + ")"
        )
        lines.append("TAP " + tap(q, dest))
        time.sleep(0.4)

    # VizieR Harvard retries for VSX and a few catalogues
    viz = CACHE / "vizier_harvard"
    viz.mkdir(parents=True, exist_ok=True)
    coords = {}
    for tic in JOB_TICS:
        obj = json.loads((CACHE / "exofop" / f"tic_{tic}.json").read_text(encoding="utf-8"))
        coords[tic] = (obj["coordinates"]["ra"], obj["coordinates"]["dec"])
    catalogues = [
        ("vsx", "B/vsx/vsx", 30),
        ("gcvs", "B/gcvs/gcvs_cat", 30),
        ("wds", "B/wds/wds", 30),
        ("sb9", "B/sb9/main", 30),
        ("asassn", "II/366/catv2021", 30),
        ("tess_ebs", "J/ApJS/258/16/tess_ebs", 20),
        ("borkovits2016", "J/MNRAS/455/4136/table2", 20),
        ("kostov2022", "J/ApJS/259/66/table1", 20),
        ("kostov2024", "J/MNRAS/527/3995/targets", 20),
        ("kostov2026", "J/AJ/171/29/table2", 20),
        ("zasche2022", "J/A+A/664/A96", 20),
        ("rowan2023", "J/MNRAS/520/2386", 20),
    ]
    for tic, (ra, dec) in coords.items():
        for key, cat, rs in catalogues:
            url = (
                "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
                + urllib.parse.urlencode(
                    {
                        "-source": cat,
                        "-c": f"{ra} {dec}",
                        "-c.rs": str(rs),
                        "-out.max": "20",
                    }
                )
            )
            dest = viz / f"{key}_{tic}.tsv"
            lines.append("VIZ " + fetch(url, dest, timeout=60))
            time.sleep(0.15)

    # SIMBAD Harvard
    sim = CACHE / "simbad_harvard"
    sim.mkdir(parents=True, exist_ok=True)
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
    ]:
        url = "https://simbad.cfa.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": ident, "output.format": "ASCII"}
        )
        lines.append("SIMBAD " + fetch(url, sim / fname, timeout=60))
        time.sleep(0.2)

    # Gaia DR4 source retry for batch 1 if still failed
    dest = CACHE / "gaia" / "dr4_source_retry_1c.json"
    q = (
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        "WHERE source_id IN (5329503318496519680,2073575717651114752,1655316649698547456)"
    )
    lines.append("TAP " + tap(q, dest))

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} lines={len(lines)}")


if __name__ == "__main__":
    main()
