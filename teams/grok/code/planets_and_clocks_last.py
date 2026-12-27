"""Last lookups for 53-grok-a-planets. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "planets_and_clocks"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TICS = ["66033395", "19492883", "356318101", "444544588"]
GAIA = [
    "3085054603332984064",
    "5631083041417681920",
    "4567467856946514816",
    "5257735896767226624",
]


def fetch(url: str, dest: Path, timeout: int = 50) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_bytes()[:40]
        if not head.startswith((b"HTTPError", b"URLError", b"Timeout", b"InvalidURL", b"OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def tap(sql: str, name: str) -> None:
    dest = CACHE / "gaia" / f"{name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def ads(q: str, name: str, rows: int = 20) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract,citation_count", "rows": rows, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        rec = {
            "q": q,
            "numFound": payload.get("response", {}).get("numFound"),
            "docs": [
                {
                    "bibcode": d.get("bibcode"),
                    "title": (d.get("title") or [None])[0],
                    "year": d.get("year"),
                    "author": (d.get("author") or [None])[0],
                    "identifier": d.get("identifier"),
                    "abstract": d.get("abstract"),
                    "citation_count": d.get("citation_count"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def extract_pdf(src: Path, dest: Path) -> None:
    if not src.exists() or src.stat().st_size < 200:
        dest.write_text("missing or failed download\n", encoding="utf-8")
        print("PDF", src.name, "missing", flush=True)
        return
    head = src.read_bytes()[:8]
    if not head.startswith(b"%PDF"):
        dest.write_text(src.read_text(encoding="utf-8", errors="replace")[:500], encoding="utf-8")
        print("PDF", src.name, "not pdf", flush=True)
        return
    try:
        reader = PdfReader(str(src))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8")
        print("PDF", src.name, "pages", len(reader.pages), "chars", len(text), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", src.name, "FAIL", type(exc).__name__, flush=True)


def grep_file(path: Path, needles: list[str]) -> list[str]:
    if not path.exists():
        return ["MISSING"]
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = []
    for n in needles:
        if n in text:
            hits.append(n)
    return hits


def main() -> None:
    print("start last", flush=True)
    pages = [
        ("https://archive.stsci.edu/hlsp/qlp", CACHE / "mast" / "qlp_hlsp_live.html"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_104_drn142_v01.pdf", CACHE / "mast" / "drn_s104.pdf"),
        ("https://archive.stsci.edu/missions-and-data/tess/data-anomalies", CACHE / "mast" / "mast_anom.html"),
        ("https://heasarc.gsfc.nasa.gov/docs/tess/data-release-notes.html", CACHE / "mast" / "heasarc_drn.html"),
        ("https://tess.mit.edu/observations/tess-data-release-notes/", CACHE / "mast" / "mit_drn2.html"),
        ("https://archive.stsci.edu/tess/tess_drn.html", CACHE / "mast" / "tess_drn.html"),
        ("https://arxiv.org/abs/2612.30798", CACHE / "arxiv" / "openorbit_abs.html"),
        ("https://arxiv.org/html/2612.30798", CACHE / "arxiv" / "openorbit.html"),
        ("https://arxiv.org/pdf/2612.30798", CACHE / "arxiv" / "openorbit.pdf"),
        ("https://arxiv.org/abs/2610.26056", CACHE / "arxiv" / "vora_abs.html"),
        ("https://arxiv.org/html/2610.26056", CACHE / "arxiv" / "vora.html"),
        ("https://arxiv.org/abs/2610.28575", CACHE / "arxiv" / "tripp_abs.html"),
        ("https://arxiv.org/html/2610.28575", CACHE / "arxiv" / "tripp.html"),
        ("https://arxiv.org/html/2612.04623", CACHE / "arxiv" / "gaia_2612_04623.html"),
        ("https://arxiv.org/html/2612.04293", CACHE / "arxiv" / "gaia_2612_04293.html"),
        ("https://arxiv.org/html/2612.07386", CACHE / "arxiv" / "gaia_2612_07386.html"),
        ("https://arxiv.org/html/2612.32025", CACHE / "arxiv" / "islam.html"),
        ("https://api.crossref.org/works/10.1093/mnras/stag515", CACHE / "pages" / "crossref_mnras.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 66033395'"),
         CACHE / "simbad" / "tap_660.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 19492883'"),
         CACHE / "simbad" / "tap_194.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 356318101'"),
         CACHE / "simbad" / "tap_356.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 444544588'"),
         CACHE / "simbad" / "tap_444.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TYC+1549-603-1&output.format=ASCII", CACHE / "simbad" / "cds_tyc356.txt"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TYC+8610-648-1&output.format=ASCII", CACHE / "simbad" / "cds_tyc444.txt"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=2MASS+J07391141-0152173&output.format=ASCII", CACHE / "simbad" / "cds_2m660.txt"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=2MASS+J09181934-3223218&output.format=ASCII", CACHE / "simbad" / "cds_2m194.txt"),
        ("https://zenodo.org/api/records?q=2612.30798&size=5", CACHE / "zenodo" / "openorbit_search.json"),
        ("https://export.arxiv.org/api/query?search_query=all:2512.07934&start=0&max_results=20", CACHE / "arxiv" / "cite_thornton2.xml"),
        ("https://github.com/search?q=356318101&type=repositories", CACHE / "pages" / "github_356_repo.html"),
        ("https://github.com/search?q=444544588&type=repositories", CACHE / "pages" / "github_444_repo.html"),
        ("https://github.com/search?q=66033395&type=repositories", CACHE / "pages" / "github_660_repo.html"),
        ("https://github.com/search?q=19492883&type=repositories", CACHE / "pages" / "github_194_repo.html"),
    ]
    for url, dest in pages:
        fetch(url, dest, timeout=70)
        time.sleep(0.3)

    ads('erratum AND bibcode:"2026MNRAS.548ag515T"', "thornton_erratum_mnras", rows=5)
    ads('full:"corrected timestamps" AND full:"Sectors 99"', "qlp_corr_s99", rows=10)
    ads('full:"2612.30798"', "openorbit_full", rows=10)
    ads('abs:"CH Ind" AND abs:tide AND year:2026', "chind_tide_2026", rows=10)

    ids3 = ",".join(GAIA[:3])
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids3})",
        "dr4_nss_0_retry",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({GAIA[3]})",
        "dr4_nss_444",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids3})",
        "dr3_acc_0_retry",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({GAIA[3]})",
        "dr3_acc_1_retry",
    )
    tap(
        "SELECT source_id, ruwe FROM gaiadr3.gaia_source "
        f"WHERE source_id IN ({GAIA[3]},{GAIA[0]},{GAIA[1]})",
        "dr3_ruwe_0",
    )
    tap(
        "SELECT source_id, ruwe FROM gaiadr3.gaia_source WHERE source_id IN ({GAIA[2]})",
        "dr3_ruwe_1",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id IN ({GAIA[0]},{GAIA[1]})",
        "dr3_class_retry",
    )
    tap(
        "SELECT table_name FROM tap_schema.tables WHERE table_name LIKE '%dr4%' "
        "AND (table_name LIKE '%nss%' OR table_name LIKE '%vimo%' OR table_name LIKE '%vim%')",
        "dr4_tables",
    )

    out = CACHE / "extract"
    out.mkdir(exist_ok=True)
    for name in [
        "drn_s99.pdf",
        "drn_s100.pdf",
        "drn_s101.pdf",
        "drn_s102.pdf",
        "drn_s103.pdf",
        "drn_s104.pdf",
        "drn_s105.pdf",
        "qlp_drn001.pdf",
        "qlp_drn002.pdf",
        "qlp_drn003.pdf",
        "qlp_drn004.pdf",
        "qlp_datadesc.pdf",
    ]:
        extract_pdf(CACHE / "mast" / name, out / (name + ".txt"))
    extract_pdf(CACHE / "arxiv" / "openorbit.pdf", out / "openorbit.pdf.txt")
    extract_pdf(CACHE / "arxiv" / "thornton.pdf", out / "thornton.pdf.txt")
    extract_pdf(CACHE / "arxiv" / "jiang.pdf", out / "jiang.pdf.txt")

    needles = TICS + GAIA
    dump = []
    for folder in [CACHE / "arxiv", CACHE / "mast", out, CACHE / "zenodo"]:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".html", ".txt", ".xml", ".json", ".md", ".csv"}:
                hits = grep_file(path, needles)
                if hits and hits != ["MISSING"]:
                    dump.append(f"{path.relative_to(CACHE)}: {', '.join(hits)}")
    s105 = CACHE / "mast" / "qlp_s105.csv"
    if s105.exists() and s105.read_bytes()[:8] != b"HTTPErro":
        text = s105.read_text(encoding="utf-8", errors="replace")
        for tic in TICS:
            dump.append(f"qlp_s105 {tic}: {'yes' if tic in text else 'no'}")
    (out / "grep_hits.txt").write_text("\n".join(dump) + "\n", encoding="utf-8")
    print("grep hits", len(dump), flush=True)

    live = CACHE / "mast" / "qlp_hlsp_live.html"
    if live.exists():
        text = live.read_text(encoding="utf-8", errors="replace")
        for key in ["Corrected timestamps", "Sector 105", "*Sector 99", "*Sector 104", "Updated:"]:
            print("LIVE", key, key in text, flush=True)
        m = re.search(r"Updated:</strong>&nbsp;([^<]+)", text)
        print("LIVE updated", m.group(1) if m else "none", flush=True)
        print("LIVE s105 listed", "Sector 105" in text, flush=True)

    print("done last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
