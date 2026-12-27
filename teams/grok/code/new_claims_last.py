"""Last lookups for 13-novelty-new-claims. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "mast", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS = [
    "4643798187526053632",
    "5612234697703939200",
    "6060833930032002176",
    "3363552132614602880",
    "5243829651635260544",
    "2007566227834657280",
    "2197919453268607744",
    "2935991578576614912",
    "2060834645625452288",
    "1872913471188045184",
]


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier", "rows": 20, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__)


def main() -> None:
    ads("bibcode:2024MNRAS.527.3995K", "kostov2024_bib")
    ads("bibcode:2026AJ....171...29K", "kostov2026_bib")
    ads("bibcode:2022ApJS..259...66K", "kostov2022_bib")
    ads('author:"Kostov" AND abs:"quadruple" AND year:2023-2026', "kostov_recent")
    ads('abs:"ASAS J024051-7326.2" OR abs:"ASASSN-V J024051"', "asas_238")
    ads('full:"ASAS J024051-7326.2"', "asas_238_full")
    ads('abs:"TYC 9151-434-1" OR abs:"TYC 9151-00434-1"', "tyc238")
    ads('full:"TYC 9151-434-1"', "tyc238_full")
    ads('abs:"TGV-71" OR abs:"TGV-80"', "tgv")
    ads('author:"Borkovits" AND abs:"TESS" AND abs:"quadruple"', "borkovits_quad")
    ads('abs:"changing eclipse depth" AND abs:"TESS"', "depth_tess")
    ads('abs:"eclipse depth variation" AND abs:"quadruple"', "depth_quad")
    ads("bibcode:2021RNAAS...5..250K", "qlp_drn001")
    ads("bibcode:2022RNAAS...6..235K", "qlp_drn002")
    ads("bibcode:2023RNAAS...7...28K", "qlp_drn003")
    ads("bibcode:2026RNAAS..10...69P", "qlp_drn004")
    ads('title:"QLP Data Release Notes 005" OR title:"QLP Data Release Notes 006"', "qlp_drn_later")
    ads('abs:"QLP" AND abs:"barycentric correction"', "qlp_bary_corr")
    ads('full:"corrected timestamps" AND full:"QLP"', "qlp_corr_time")

    for i in range(0, len(IDS), 3):
        chunk = ",".join(IDS[i : i + 3])
        tap(
            "SELECT source_id, nss_solution_type "
            f"FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ({chunk})",
            f"dr3_acc_{i//3}",
        )
        tap(
            "SELECT source_id, solution_type, period "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({chunk})",
            f"dr4_nss_retry_{i//3}",
        )

    # VizieR Kostov catalogues
    for cat, name in (
        ("J/ApJS/259/66", "kostov2022"),
        ("J/MNRAS/527/3995", "kostov2024"),
        ("J/AJ/171/29", "kostov2026"),
    ):
        fetch(
            f"https://vizier.idia.ac.za/viz-bin/asu-txt?-source={cat}&-out.max=5",
            CACHE / "vizier" / f"{name}_head.txt",
            timeout=60,
        )

    tics = [
        "238878215",
        "125787704",
        "412074304",
        "59453672",
        "370440624",
        "414026507",
        "470026602",
        "306768262",
        "11479549",
        "195335089",
    ]
    for tic in tics:
        fetch(
            f"https://vizier.idia.ac.za/viz-bin/asu-txt?-source=J/ApJS/259/66&TIC={tic}",
            CACHE / "vizier" / f"k2022_{tic}.txt",
            timeout=45,
        )
        fetch(
            f"https://vizier.idia.ac.za/viz-bin/asu-txt?-source=J/MNRAS/527/3995&TIC={tic}",
            CACHE / "vizier" / f"k2024_{tic}.txt",
            timeout=45,
        )
        fetch(
            f"https://vizier.idia.ac.za/viz-bin/asu-txt?-source=J/AJ/171/29&TIC={tic}",
            CACHE / "vizier" / f"k2026_{tic}.txt",
            timeout=45,
        )

    # VSX detail pages
    for oid, name in (
        ("74848", "asas_j024051"),
        ("732870", "asassn_11479549"),
        ("2081043", "ztf_195335089"),
        ("732273", "asassn_306768262"),
        ("740792", "asassn_414026507"),
        ("2132869", "ztf_470026602"),
    ):
        fetch(
            f"https://www.aavso.org/vsx/index.php?view=detail.top&oid={oid}",
            CACHE / "vsx" / f"{name}.html",
            timeout=45,
        )

    # ASAS-SN detail pages found in cones
    fetch(
        "https://asas-sn.osu.edu/variables/9f8feed5-9f9a-53c1-be08-4ad7adc1a217",
        CACHE / "pages" / "asassn_detail_238.html",
        timeout=45,
    )

    # QLP RNAAS and TESS DRNs
    fetch("https://arxiv.org/pdf/2104.13478", CACHE / "mast" / "qlp_drn001.pdf", timeout=45)
    fetch("https://iopscience.iop.org/article/10.3847/2515-5172/ac2ef0/pdf", CACHE / "mast" / "qlp_drn001_iop.pdf", timeout=45)
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_14_drn19_v02.pdf",
        CACHE / "mast" / "drn_s14.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_15_drn21_v02.pdf",
        CACHE / "mast" / "drn_s15.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_80_drn112_v02.pdf",
        CACHE / "mast" / "drn_s80.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_85_drn118_v02.pdf",
        CACHE / "mast" / "drn_s85.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_100_drn137_v01.pdf",
        CACHE / "mast" / "drn_s100.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_104_drn142_v01.pdf",
        CACHE / "mast" / "drn_s104.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_multisector_14_86_drn122_v01.pdf",
        CACHE / "mast" / "drn_ms_14_86.pdf",
        timeout=60,
    )

    # QLP product description as text via pdftotext later; also HTML notes
    fetch(
        "https://archive.stsci.edu/hlsp/qlp",
        CACHE / "mast" / "qlp_hlsp2.html",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/contents/newsletters/2024-issue-02/tess-qlp-timestamp-correction.html",
        CACHE / "mast" / "mast_news_qlp.html",
        timeout=30,
    )
    fetch(
        "https://outerspace.stsci.edu/display/TESS/TESS+Observations",
        CACHE / "mast" / "tess_obs.html",
        timeout=45,
    )

    # SIMBAD TAP
    simbad = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
    for tic, gaia in (
        ("238878215", "4643798187526053632"),
        ("125787704", "5612234697703939200"),
        ("412074304", "6060833930032002176"),
        ("59453672", "3363552132614602880"),
        ("370440624", "5243829651635260544"),
        ("414026507", "2007566227834657280"),
        ("470026602", "2197919453268607744"),
        ("306768262", "2935991578576614912"),
        ("11479549", "2060834645625452288"),
        ("195335089", "1872913471188045184"),
    ):
        q = (
            "SELECT main_id, otype_txt FROM basic JOIN ident ON oid=ident.oidref "
            f"WHERE id='Gaia DR3 {gaia}'"
        )
        data = urllib.parse.urlencode(
            {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}
        ).encode()
        dest = CACHE / "pages" / f"simbad_{tic}.json"
        try:
            req = urllib.request.Request(simbad, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=45) as resp:
                dest.write_bytes(resp.read())
            print("SIMBAD", tic, dest.stat().st_size)
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
            print("SIMBAD", tic, "FAIL", type(exc).__name__)
        time.sleep(0.3)


if __name__ == "__main__":
    main()
