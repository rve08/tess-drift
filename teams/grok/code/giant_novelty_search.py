"""Lookups for 38-grok-giant. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "giant_novelty"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "simbad"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
GIANT = "5593826360487373696"
TIC = "150085705"
RA = "117.0976427"
DEC = "-34.3848383"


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
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
        print("TAP", name, "skip", flush=True)
        return
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.7)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


def ads(q: str, name: str, rows: int = 20) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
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


def main() -> None:
    print("start giant_novelty", flush=True)
    cone30 = f"-c={RA}%20{DEC}&-c.rs=30"
    cone20 = f"-c={RA}%20{DEC}&-c.rs=20"
    cone60 = f"-c={RA}%20{DEC}&-c.rs=60"

    vizier("IV/38/tic", f"TIC={TIC}", "tic")
    vizier("I/355/gaiadr3", f"Source={GIANT}", "gaia_dr3")
    vizier("B/vsx/vsx", cone30, "vsx")
    vizier("II/366/catv2021", cone30, "asassn")
    vizier("B/gcvs/gcvs_cat", cone30, "gcvs")
    vizier("II/246/out", cone20, "twomass")
    vizier("I/259/tyc2", cone30, "tyc2")
    vizier("II/125/main", cone60, "iras_psc")
    vizier("II/156A/main", cone60, "iras_fsc")
    vizier("II/328/allwise", cone20, "allwise")
    vizier("II/311/wise", cone20, "wise")
    vizier("V/137D/XH", cone30, "xmm")
    vizier("II/312/ais", cone30, "galex")
    vizier("III/135A/catalog", cone30, "hd")
    vizier("I/239/hip_main", cone30, "hip")
    vizier("V/50/catalog", cone30, "ppm")
    vizier("I/322A/out", cone30, "ucac4")
    vizier("I/345/gaia2", f"Source={GIANT}", "gaia_dr2")
    vizier("III/272", cone30, "szczerba")
    vizier("J/A+A/386/517", cone30, "torun")
    vizier("J/A+A/458/203", cone30, "postagb")
    vizier("B/gcvs/vartype", cone30, "gcvs_type")
    vizier("J/AJ/156/241/table4", cone30, "atlas")
    vizier("II/264/asas3", cone20, "asas3")
    vizier("J/ApJS/249/18/table2", cone20, "ztf")
    vizier("B/sb9/main", cone30, "sb9")
    vizier("B/wds/wds", cone30, "wds")
    vizier("V/84/clusters", cone60, "clusters")
    vizier("J/MNRAS/427/343", cone30, "soybean")
    vizier("J/ApJS/258/16", f"TIC={TIC}", "prsa")
    vizier("I/358/veb", f"Source={GIANT}", "gaia_veb")
    vizier("I/357", f"Source={GIANT}", "i357")

    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
        "radial_velocity, teff_gspphot, phot_variable_flag, ruwe FROM gaiadr3.gaia_source "
        f"WHERE source_id = {GIANT}",
        "dr3_src",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        f"WHERE source_id = {GIANT}",
        "dr4_src",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id = {GIANT}",
        "dr4_nss",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id = {GIANT}",
        "dr3_nss",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id = {GIANT}",
        "dr3_class",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr4.vari_classifier_result "
        f"WHERE source_id = {GIANT}",
        "dr4_class",
    )

    fetch(
        f"https://asas-sn.osu.edu/variables?ra={RA}&dec={DEC}&radius=1.0",
        CACHE / "pages" / "asassn_cone.html",
        timeout=30,
    )
    fetch(
        f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{TIC}&submit=submit+id",
        CACHE / "simbad" / "harvard_tic.html",
        timeout=40,
    )
    fetch(
        f"https://simbad.harvard.edu/simbad/sim-id?Ident=Gaia+DR3+{GIANT}&submit=submit+id",
        CACHE / "simbad" / "harvard_gaia.html",
        timeout=40,
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+150085705&output.format=ASCII",
        CACHE / "simbad" / "cds_tic.txt",
        timeout=30,
    )

    for q, name in (
        (f'full:"{GIANT}"', "gaia"),
        (f'full:"{TIC}" OR identifier:"TIC {TIC}"', "tic"),
        ('full:"ASASSN-V J074823.43-342305.3"', "asassn"),
        ('full:"2MASS J07482343-3423053" OR full:"07482343-3423053"', "twomass"),
        ('full:"TIC 150085705"', "ticname"),
    ):
        ads(q, name)
    ads(
        'year:2026 AND (abs:"Gaia DR4" OR abs:"Gaia Data Release 4") AND (abs:"black hole" OR abs:"dark companion" OR abs:"long eclipse" OR abs:eclipse)',
        "dr4_dark_2026",
        rows=30,
    )
    ads(
        'year:2026 AND (citations(bibcode:2026arXiv261230798E) OR citations(bibcode:2026arXiv261204623A))',
        "cites_openorbit_arenou",
        rows=20,
    )
    ads(
        'abs:"epsilon Aurigae" OR abs:"eps Aur" OR abs:"Epsilon Aurigae"',
        "eps_aur",
        rows=15,
    )
    ads(
        '(abs:"yellow giant" OR abs:"yellow supergiant" OR abs:"luminous giant") AND (abs:disc OR abs:disk) AND (abs:eclipse OR abs:fade)',
        "disc_giants",
        rows=20,
    )

    arxiv(f'all:"{GIANT}"', "gaia")
    arxiv(f'all:"{TIC}"', "tic")
    arxiv('all:"ASASSN-V J074823.43-342305.3"', "asassn")

    for arxid, name in (
        ("2612.10109", "p2612_10109"),
        ("2612.21476", "p2612_21476"),
        ("2612.30798", "openorbit"),
        ("2612.04623", "arenou"),
        ("2612.32025", "islam"),
        ("2612.07386", "damerdji"),
        ("2612.04293", "gaia_dr4"),
    ):
        fetch(f"https://arxiv.org/pdf/{arxid}", CACHE / "pages" / f"{name}.pdf", timeout=80)
        time.sleep(1)
        fetch(f"https://arxiv.org/html/{arxid}", CACHE / "pages" / f"{name}.html", timeout=60)
        time.sleep(1)

    print("done giant_novelty", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
