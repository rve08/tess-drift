"""Name searches, SIMBAD TAP, papers, and retries for 48-grok-a-night-finds."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "night_finds"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))

NAMES = {
    "450662599": ['"TYC 8975-1806-1"', '"TYC 8975-01806-1"', '"GDS_J1227431-613302"', '"ASASSN-V J122743.19-613301.8"'],
    "453535118": ['"HD 118992"', '"TYC 8667-332-1"', '"TYC 8667-00332-1"'],
    "349202681": ['"TYC 6539-2563-1"', '"TYC 6539-02563-1"'],
    "311730600": ['"ASAS J120614-6949.4"', '"TYC 9231-366-1"', '"TYC 9231-00366-1"'],
    "115396972": ['"TYC 2126-203-1"', '"TYC 2126-00203-1"'],
    "343482122": ['"HD 143660"', '"TYC 9040-938-1"', '"TYC 9040-00938-1"', '"RST 5041"', '"RST5041"'],
    "386212252": ['"TYC 5966-1986-1"', '"TYC 5966-01986-1"', '"ASASSN-V J072633.09-161956.1"'],
    "313490382": ['"V0402 Cen"', '"V402 Cen"', '"TYC 8995-4841-1"', '"TYC 8995-04841-1"'],
    "136272989": ['"GT Lup"', '"TYC 8695-1062-1"', '"TYC 8695-01062-1"'],
    "182835633": ['"AU Pup"', '"TYC 7668-1701-1"', '"TYC 7668-01701-1"'],
    "155891372": ['"ASAS J081634-2422.4"', '"TYC 6556-15-1"', '"TYC 6556-00015-1"'],
    "276984693": ['"NSVS 3243380"', '"ZTF J203807.07+585508.6"'],
    "108039145": ['"ASAS J183853+0502.6"', '"TYC 455-24-1"', '"TYC 0455-00024-1"', '"TYC 455-00024-1"'],
}

PAPERS = [
    ("thornton_2512.07934", "https://arxiv.org/pdf/2512.07934"),
    ("thornton_2512.07934_html", "https://arxiv.org/html/2512.07934"),
    ("openorbit_2612.30798", "https://arxiv.org/pdf/2612.30798"),
    ("openorbit_2612.30798_html", "https://arxiv.org/html/2612.30798"),
    ("islam_2612.32025", "https://arxiv.org/pdf/2612.32025"),
    ("arenou_2612.04623", "https://arxiv.org/pdf/2612.04623"),
    ("gaia_2612.04293", "https://arxiv.org/pdf/2612.04293"),
    ("damerdji_2612.07386", "https://arxiv.org/pdf/2612.07386"),
    ("baum_2025", "https://arxiv.org/pdf/2509.00000"),
]


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_bytes()[:40]
        if not head.startswith((b"HTTPError", b"URLError", b"Timeout", b"InvalidURL", b"OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def tap(url: str, sql: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith(("{", "[")):
        print("TAP", dest.name, "skip", flush=True)
        return True
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                dest.write_bytes(resp.read())
            print("TAP", dest.name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.8)
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", dest.name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 3)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", dest.name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40:
        rec = json.loads(dest.read_text(encoding="utf-8"))
        if not rec.get("error"):
            print("ADS", name, "skip", rec.get("numFound"), flush=True)
            return
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40)
    time.sleep(3.0)


def extract_pdf(pdf: Path, txt: Path) -> None:
    try:
        from pypdf import PdfReader
    except Exception as exc:  # noqa: BLE001
        txt.write_text("pypdf missing: " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "no pypdf", flush=True)
        return
    try:
        reader = PdfReader(str(pdf))
        pages = [(page.extract_text() or "") for page in reader.pages]
        txt.write_text("\n".join(pages), encoding="utf-8")
        print("PDF", pdf.name, "pages", len(reader.pages), "chars", txt.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        txt.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    print("start night_finds_follow", flush=True)
    ids0 = "6054925704310074112,6064520386343724032,5615836663438325632"
    tap(
        TAP,
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids0})",
        CACHE / "gaia" / "dr4_eb_0_retry.json",
    )
    tap(
        TAP,
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids0})",
        CACHE / "gaia" / "dr4_acc_0_retry.json",
    )
    ids1 = "5832340398580067328,5855910831165802880,4533913957533027328"
    tap(
        TAP,
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids1})",
        CACHE / "gaia" / "dr4_acc_1_retry.json",
    )
    tap(
        TAP,
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        f"WHERE source_id IN ({ids1})",
        CACHE / "gaia" / "dr4_src_1_retry.json",
    )

    for s in STARS:
        tic = s["tic"]
        gaia = s["gaia_dr3"]
        ra = s["ra"]
        dec = s["dec"]
        tap(
            SIMBAD_TAP,
            "SELECT TOP 5 b.main_id, b.otype, i.id FROM ident AS i "
            "JOIN basic AS b ON i.oidref = b.oid "
            f"WHERE i.id = 'TIC {tic}'",
            CACHE / "simbad" / f"tap_tic_{tic}.json",
        )
        tap(
            SIMBAD_TAP,
            "SELECT TOP 20 b.main_id, r.bibcode FROM ident AS i "
            "JOIN basic AS b ON i.oidref = b.oid "
            "JOIN has_ref AS h ON h.oidref = b.oid "
            "JOIN ref AS r ON r.oidbibref = h.oidbibref "
            f"WHERE i.id = 'TIC {tic}'",
            CACHE / "simbad" / f"tap_refs_{tic}.json",
        )
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"cds_tic_{tic}.txt",
            timeout=35,
        )
        fetch(
            f"https://www.aavso.org/vsx/index.php?view=detail.top&oid=",
            CACHE / "pages" / f"vsx_placeholder_{tic}.html",
            timeout=5,
        )
        vizier("B/vsx/vsx", f"Name=TIC+{tic}", f"vsxname_{tic}")
        for i, name in enumerate(NAMES.get(tic, [])):
            ads(f"full:{name}", f"name_{tic}_{i}")
            arxiv(f"all:{name}", f"name_{tic}_{i}")
        fetch(
            "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": gaia, "size": 8}),
            CACHE / "zenodo" / f"gaia_{tic}.json",
            timeout=40,
        )
        fetch(
            "https://api.github.com/search/code?" + urllib.parse.urlencode({"q": tic}),
            CACHE / "pages" / f"github_tic_{tic}.json",
            timeout=30,
        )

    ads('full:"AU Pup" AND (apsidal OR KE OR "third" OR triple OR "eclipse timing" OR period)', "aupup_apsidal", rows=20)
    ads('full:"AU Pup"', "aupup_all", rows=25)
    ads('full:"V0402 Cen" OR full:"V402 Cen"', "v402cen", rows=20)
    ads('full:"GT Lup"', "gtlup", rows=20)
    ads('full:"HD 118992"', "hd118992", rows=20)
    ads('full:"HD 143660"', "hd143660", rows=20)
    ads('full:"NSVS 3243380"', "nsvs3243380", rows=15)
    ads('author:Thornton AND year:2025-2026 AND abs:circumbinary', "thornton", rows=8)
    ads('full:"115396972"', "tic115_again", rows=8)
    ads('full:"AU Pup" AND (apsidal OR "apsidal motion")', "aupup_apsidal2", rows=15)

    for name, url in PAPERS:
        dest = CACHE / "pages" / f"{name}.pdf" if url.endswith(".pdf") or "/pdf/" in url else CACHE / "pages" / f"{name}.html"
        if name.endswith("_html"):
            dest = CACHE / "pages" / f"{name}.html"
        fetch(url, dest, timeout=80)
        time.sleep(1.0)

    pages = CACHE / "pages"
    for pdf in sorted(pages.glob("*.pdf")):
        txt = pdf.with_suffix(".txt")
        if pdf.stat().st_size > 1000 and not pdf.read_bytes()[:8].startswith(b"HTTP"):
            extract_pdf(pdf, txt)

    ids = []
    for s in STARS:
        ids.extend([s["tic"], s["gaia_dr3"], s.get("gaia_dr2") or ""])
    ids.extend(
        [
            "HD 118992",
            "HD 143660",
            "V0402 Cen",
            "V402 Cen",
            "GT Lup",
            "AU Pup",
            "NSVS 3243380",
            "ASAS J120614-6949.4",
            "ASAS J081634-2422.4",
            "ASAS J183853+0502.6",
        ]
    )
    for path in sorted(pages.glob("*.txt")) + sorted(pages.glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [i for i in ids if i and i in text]
        print("GREP", path.name, hits or "none", flush=True)

    print("done night_finds_follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
