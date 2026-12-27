"""Follow-up lookups for 53-grok-a-planets. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "planets_and_clocks"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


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


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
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


def main() -> None:
    print("start follow", flush=True)
    ads('citations(bibcode:"2026MNRAS.548ag515T")', "thornton_cites_mnras", rows=50)
    ads('bibcode:"2026MNRAS.548ag515T"', "thornton_mnras", rows=5)
    ads('full:"corrected timestamps" AND full:"QLP"', "qlp_corr_time", rows=15)
    ads('full:"Sectors 99" AND full:"QLP" AND (full:timestamp OR full:barycentric)', "qlp_s99_ts", rows=15)
    ads('abs:"Thornton" AND abs:"CH Ind"', "thornton_chind", rows=10)
    ads('full:"2608.13269"', "jiang_full", rows=10)
    ads('title:"Detection of 27 candidate circumbinary planets"', "thornton_pubtitle", rows=5)
    ads('full:"356318101" OR full:"TYC 1549-603-1" OR full:"TYC 1549-00603-1"', "name_356", rows=10)
    ads('full:"444544588" OR full:"TYC 8610-648-1" OR full:"TYC 8610-00648-1"', "name_444", rows=10)
    ads('full:"66033395" OR full:"3085054603332984064"', "name_660", rows=10)
    ads('full:"19492883" OR full:"5631083041417681920"', "name_194", rows=10)

    pages = [
        ("https://arxiv.org/html/2608.13269", CACHE / "arxiv" / "jiang.html"),
        ("https://arxiv.org/html/2610.22625", CACHE / "arxiv" / "oddo.html"),
        ("https://arxiv.org/pdf/2610.22625", CACHE / "arxiv" / "oddo.pdf"),
        ("https://arxiv.org/abs/2610.22625", CACHE / "arxiv" / "oddo_abs.html"),
        ("https://arxiv.org/html/2608.00173", CACHE / "arxiv" / "rice.html"),
        ("https://arxiv.org/pdf/2608.00173", CACHE / "arxiv" / "rice.pdf"),
        ("https://arxiv.org/abs/2608.00173", CACHE / "arxiv" / "rice_abs.html"),
        ("https://arxiv.org/html/2612.13025", CACHE / "arxiv" / "delser.html"),
        ("https://arxiv.org/pdf/2612.13025", CACHE / "arxiv" / "delser.pdf"),
        ("https://arxiv.org/abs/2612.13025", CACHE / "arxiv" / "delser_abs.html"),
        ("https://arxiv.org/html/2309.14200", CACHE / "arxiv" / "kostov2024.html"),
        ("https://arxiv.org/pdf/2309.14200", CACHE / "arxiv" / "kostov2024.pdf"),
        ("https://arxiv.org/abs/2309.14200", CACHE / "arxiv" / "kostov2024_abs.html"),
        ("https://arxiv.org/html/2512.07934v2", CACHE / "arxiv" / "thornton_v2html.html"),
        ("https://ui.adsabs.harvard.edu/abs/2026MNRAS.548ag515T/citations", CACHE / "pages" / "ads_mnras_cites.html"),
        ("https://academic.oup.com/mnras/article/548/1/stag515", CACHE / "pages" / "mnras_thornton.html"),
        ("https://doi.org/10.1093/mnras/stag515", CACHE / "pages" / "doi_thornton.html"),
        ("https://zenodo.org/api/records/21919189", CACHE / "zenodo" / "jiang_21919189.json"),
        ("https://zenodo.org/records/21919189", CACHE / "zenodo" / "jiang_21919189.html"),
        ("https://zenodo.org/api/records/25590811/files/74_star_pairs_changing_eclipses.zip/content", CACHE / "zenodo" / "stasiulis.zip"),
        ("https://zenodo.org/api/records/25586425", CACHE / "zenodo" / "liang.json"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_99_drn135_v01.pdf", CACHE / "mast" / "drn_s99.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_100_drn137_v01.pdf", CACHE / "mast" / "drn_s100.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_101_drn138_v01.pdf", CACHE / "mast" / "drn_s101.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_102_drn140_v01.pdf", CACHE / "mast" / "drn_s102.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_103_drn141_v01.pdf", CACHE / "mast" / "drn_s103.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_104_drn142_v01.pdf", CACHE / "mast" / "drn_s104.pdf"),
        ("https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_105_drn143_v01.pdf", CACHE / "mast" / "drn_s105.pdf"),
        ("https://archive.stsci.edu/hlsps/qlp/download_scripts/hlsp_qlp_tess_ffi_s0105_tess_v01_llc-fits.sh", CACHE / "mast" / "qlp_s105.sh"),
        ("https://archive.stsci.edu/hlsps/qlp/target_lists/s0105.csv", CACHE / "mast" / "qlp_s105.csv"),
        ("https://archive.stsci.edu/hlsps/qlp/download_scripts/hlsp_qlp_tess_ffi_s0099_tess_v01_llc-fits.sh", CACHE / "mast" / "qlp_s99.sh"),
        ("https://outerspace.stsci.edu/display/TESS/TESS+Data+Release+Notes", CACHE / "mast" / "outerspace_drn2.html"),
        ("https://heasarc.gsfc.nasa.gov/docs/tess/data-release-notes.html", CACHE / "mast" / "heasarc_drn.html"),
        ("https://tess.mit.edu/observations/tess-data-release-notes/", CACHE / "mast" / "mit_drn2.html"),
        ("https://archive.stsci.edu/missions-and-data/tess/data-anomalies", CACHE / "mast" / "mast_anom.html"),
        ("https://archive.stsci.edu/tess/tess_drn.html", CACHE / "mast" / "tess_drn.html"),
        ("https://simbad.u-strasbg.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 66033395'"),
         CACHE / "simbad" / "tap_660.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
         + urllib.parse.quote("SELECT main_id, ra, dec FROM basic JOIN ident ON oid=oidref WHERE id='TIC 19492883'"),
         CACHE / "simbad" / "tap_194.json"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TYC+1549-603-1&output.format=ASCII", CACHE / "simbad" / "cds_tyc356.txt"),
        ("https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TYC+8610-648-1&output.format=ASCII", CACHE / "simbad" / "cds_tyc444.txt"),
        ("https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=114.79745-1.87145&-c.rs=30", CACHE / "vizier" / "vsx_cds_660.tsv"),
        ("https://github.com/derek/transit-trials", CACHE / "pages" / "github_tts.html"),
        ("https://arxiv.org/abs/2612.30798", CACHE / "arxiv" / "openorbit_abs.html"),
        ("https://arxiv.org/html/2612.30798", CACHE / "arxiv" / "openorbit.html"),
        ("https://export.arxiv.org/api/query?search_query=all:2512.07934&start=0&max_results=20", CACHE / "arxiv" / "cite_thornton2.xml"),
        ("https://api.crossref.org/works/10.1093/mnras/stag515", CACHE / "pages" / "crossref_mnras.json"),
    ]
    for url, dest in pages:
        fetch(url, dest, timeout=80)
        time.sleep(0.3)

    ids3 = "3085054603332984064,5631083041417681920,4567467856946514816"
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids3})",
        "dr4_nss_0_retry",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids3})",
        "dr3_acc_0_retry",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        "WHERE source_id IN (5257735896767226624)",
        "dr3_acc_1_retry",
    )
    tap(
        "SELECT source_id, ruwe FROM gaiadr3.gaia_source "
        "WHERE source_id IN (5257735896767226624,3085054603332984064,5631083041417681920)",
        "dr3_ruwe_0",
    )
    tap(
        "SELECT source_id, ruwe FROM gaiadr3.gaia_source WHERE source_id IN (4567467856946514816)",
        "dr3_ruwe_1",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        "WHERE source_id IN (3085054603332984064,5631083041417681920)",
        "dr3_class_retry",
    )
    print("done follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
