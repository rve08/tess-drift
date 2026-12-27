"""Follow-up lookups for 19-grok-a4. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "second_disc_laps"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "simbad", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
DISC = {"gaia": "427087807010098048", "ra": "9.490718", "dec": "60.373201"}
QUADS = [
    ("458740670", "5351127310598407680", "160.808041", "-57.895036", "2MASS J10431395-5753421"),
    ("271186951", "5329659041142860032", "132.355810", "-46.868019", "2MASS J08492539-4652049"),
    ("414475823", "5880732619728164736", "224.211166", "-57.685889", "2MASS J14565068-5741091"),
    ("466187603", "5240486208614271488", "165.271422", "-63.854029", "2MASS J11010515-6351145"),
    ("29046597", "5328736825763543680", "132.628966", "-47.587201", "2MASS J08503096-4735139"),
]


def already(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 8:
        return False
    head = path.read_bytes()[:90].decode("utf-8", errors="replace")
    return not any(
        b in head
        for b in ("HTTPError", "URLError", "Timeout", "timed out", "InvalidURL", "Error=Table")
    )


def ads(q: str, name: str, rows: int = 15) -> None:
    dest = CACHE / "ads" / f"{name}.json"
    if already(dest):
        print("ADS", name, "skip", flush=True)
        return
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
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


def fetch(url: str, dest: Path, timeout: int = 50) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if already(dest) and dest.stat().st_size > 200:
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
    if already(dest) and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
        print("TAP", name, "skip", dest.stat().st_size, flush=True)
        return
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            dest.write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.9)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def vizier(source: str, extra: str, name: str, maxn: str = "20") -> None:
    url = (
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source="
        + source
        + "&"
        + extra
        + "&-out.max="
        + maxn
    )
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=50)
    time.sleep(0.2)


def main() -> None:
    print("start a4 follow", flush=True)
    gid = DISC["gaia"]
    ra, dec = DISC["ra"], DISC["dec"]
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro "
        f"WHERE source_id = {gid}",
        "disc_dr4_nls2",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id = {gid}",
        "disc_dr3_class3",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id = {gid}",
        "disc_dr4_eb2",
    )

    vizier("J/ApJS/259/66/table1", "", "kostov2022_full", "unlimited")
    vizier("J/MNRAS/527/3995/targets", "", "kostov2024_targets_full", "unlimited")
    vizier("J/MNRAS/527/3995/bincomp", "", "kostov2024_bincomp_full", "unlimited")
    vizier("J/AJ/171/29/table2", "", "kostov2026_t2_full", "unlimited")
    vizier("J/AJ/171/29/table1", "", "kostov2026_t1_full", "unlimited")

    # Zasche / Vaessen / Adam catalogues commonly used for 2+2 systems
    for src, name in (
        ("J/A+A/630/A128", "zasche2019"),
        ("J/A+A/642/A63", "zasche2020"),
        ("J/A+A/667/A129", "zasche2022"),
        ("J/A+A/688/A161", "zasche2024"),
        ("J/A+A/702/A234", "zasche2025"),
        ("J/MNRAS/520/3125", "vaessen_guess"),
        ("J/AJ/168/232", "adam_guess"),
    ):
        vizier(src, "-c=0%200&-c.rs=1", f"probe_{name}")

    cone = f"-c={ra}%20{dec}&-c.rs=30"
    vizier("V/156/dr8", cone, "disc_lamost_dr8")
    vizier("V/162/dr9", cone, "disc_lamost_dr9")
    vizier("V/164", cone, "disc_lamost_v164")
    vizier("J/ApJS/256/14", cone, "disc_ztf_ofek")
    vizier("J/AJ/159/198", cone, "disc_ztf_graham")
    vizier("I/358/vclassre", f"Source={gid}", "disc_vclass")
    vizier("B/vsx/vsx", "Name=V0339%20Cas", "disc_vsx_v0339b")

    fetch(
        "https://www.aavso.org/vsx/index.php?view=detail.top&oid=6670",
        CACHE / "vsx" / "v0339.html",
        timeout=30,
    )
    fetch(
        "https://vsx.aavso.org/index.php?view=detail.top&oid=6670",
        CACHE / "vsx" / "v0339b.html",
        timeout=30,
    )
    fetch(
        "https://ibvs.konkoly.hu/pub/ibvs/4901/4906.ps.gz",
        CACHE / "pages" / "ibvs4906.ps.gz",
        timeout=40,
    )
    fetch(
        "https://ibvs.konkoly.hu/pub/ibvs/4901/4906.pdf",
        CACHE / "pages" / "ibvs4906.pdf",
        timeout=40,
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=V0339+Cas",
        CACHE / "simbad" / "v0339_cds.html",
        timeout=25,
    )
    fetch(
        "https://simbad.harvard.edu/simbad/sim-id?Ident=V0339+Cas",
        CACHE / "simbad" / "v0339_harvard.html",
        timeout=30,
    )
    fetch(
        "https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+284435532",
        CACHE / "simbad" / "tic284_harvard.html",
        timeout=30,
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx&Name=V0339%20Cas",
        CACHE / "pages" / "vsx_vizier_v0339.html",
        timeout=30,
    )

    ads('full:"V0339 Cas" OR abs:"V0339 Cas" OR object:"V0339 Cas"', "name_v0339b")
    ads('full:"V 339 Cas" OR abs:"V 339 Cas"', "name_v339cas")
    ads('full:"ZTFJ003757.77+602223.5" OR full:"ZTF J003757.77+602223.5"', "ztf_disc")
    ads('full:"284435532"', "ticdisc_bare")
    ads('full:"427087807010098048"', "gaia_disc_bare")
    ads("citations(bibcode:2000IBVS.4906....1K)", "cite_ibvs4906", rows=10)
    ads('year:2022-2026 AND (abs:Zasche OR abs:Vaessen OR abs:Adam) AND abs:quadruple', "zasche_vaessen_adam", rows=20)
    ads('full:"V0339 Cas" OR abs:"UXOR" AND abs:Cassiopeia', "uxor_cas", rows=10)

    ids = ",".join(g for _, g, _, _, _ in QUADS)
    tap(
        "SELECT source_id, nss_solution_type, period, eccentricity FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_nss",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr4_nss",
    )
    tap(
        "SELECT source_id, non_single_star, phot_variable_flag, ruwe FROM gaiadr3.gaia_source "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_src",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_acc",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        "quad_dr4_acc",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_eb",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        "quad_dr4_eb",
    )

    for tic, gaia, qra, qdec, twomass in QUADS:
        ads(f'full:"{gaia}" OR abs:"{gaia}"', f"gaia_{tic}")
        ads(f'full:"{twomass}" OR full:"{twomass.replace("2MASS ", "")}"', f"tm_{tic}")
        vizier("B/vsx/vsx", f"-c={qra}%20{qdec}&-c.rs=30", f"vsx_{tic}")
        vizier("II/366/catv2021", f"-c={qra}%20{qdec}&-c.rs=30", f"asassn_{tic}")
        vizier("B/gcvs/gcvs_cat", f"-c={qra}%20{qdec}&-c.rs=30", f"gcvs_{tic}")
        vizier("I/357", f"Source={gaia}", f"i357_{tic}")
        vizier("J/ApJS/259/66/table1", f"TIC={tic}", f"k22tic_{tic}")
        vizier("J/MNRAS/527/3995/targets", f"TIC={tic}", f"k24tic_{tic}")
        vizier("J/AJ/171/29/table2", f"TIC={tic}", f"k26tic_{tic}")
        fetch(
            f"https://export.arxiv.org/api/query?search_query=all:%22{gaia}%22&start=0&max_results=5",
            CACHE / "arxiv" / f"gaia_{tic}.xml",
            timeout=40,
        )
        time.sleep(3.0)

    fetch("https://arxiv.org/html/2309.14200", CACHE / "pages" / "kostov2024b.html", timeout=50)
    fetch("https://arxiv.org/html/2510.27470", CACHE / "pages" / "kostov2026.html", timeout=50)
    fetch("https://ar5iv.labs.arxiv.org/html/2504.17298", CACHE / "pages" / "zasche2025.html", timeout=50)
    fetch("https://ar5iv.labs.arxiv.org/html/2208.05007", CACHE / "pages" / "zasche2022.html", timeout=50)
    print("done a4 follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
