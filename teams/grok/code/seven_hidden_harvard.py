"""Harvard VizieR retries and paper/table greps. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
IDS = ",".join(s["gaia_dr4"] for s in STARS)
NEEDLES = []
for s in STARS:
    NEEDLES.extend([s["tic"], s["gaia_dr4"]])
HOST = "vizier.cfa.harvard.edu"


def ads(q: str, name: str, rows: int = 15) -> None:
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
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140], flush=True)


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=70) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=35)
    time.sleep(0.2)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "missing", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def main() -> None:
    print("start harvard", flush=True)
    tap(
        "SELECT * FROM gaiadr3.nss_non_linear_spectro WHERE source_id IN (" + IDS + ")",
        "dr3_nls_star",
    )
    tap(
        "SELECT * FROM gaiadr4.nss_non_linear_spectro WHERE source_id IN (" + IDS + ")",
        "dr4_nls_star",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ("
        + IDS
        + ")",
        "dr3_acc_retry",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ("
        + IDS
        + ")",
        "dr3_nss_retry",
    )

    for s in STARS:
        tic = s["tic"]
        gaia = s["gaia_dr4"]
        ra = s["ra"]
        dec = s["dec"]
        cone = f"-c={ra}%20{dec}&-c.rs=30"
        vizier("B/vsx/vsx", cone, f"h_vsx_{tic}")
        vizier("II/366/catv2021", cone, f"h_asassn_{tic}")
        vizier("B/gcvs/gcvs_cat", cone, f"h_gcvs_{tic}")
        vizier("B/wds/wds", cone, f"h_wds_{tic}")
        vizier("B/sb9/main", cone, f"h_sb9_{tic}")
        vizier("J/MNRAS/455/4136", f"-c={ra}%20{dec}&-c.rs=20", f"h_kepler_{tic}")
        vizier("J/MNRAS/485/2562", f"-c={ra}%20{dec}&-c.rs=20", f"h_ogle_{tic}")
        vizier("J/ApJS/259/66", f"-c={ra}%20{dec}&-c.rs=20", f"h_tgv_{tic}")
        vizier("I/357/tboasb1", f"Source={gaia}", f"h_dr3sb1_{tic}")
        vizier("I/357/sb1", f"Source={gaia}", f"h_dr3sb1b_{tic}")
        vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"h_czav_{tic}")
        vizier("J/ApJS/258/16", f"TIC={tic}", f"h_prsa_{tic}")
        vizier("I/358/veb", f"Source={gaia}", f"h_veb_{tic}")
        vizier("I/355/gaiadr3", f"Source={gaia}", f"h_gaia_{tic}")
        fetch(
            f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0",
            CACHE / "pages" / f"asassn_cone_{tic}.html",
            timeout=30,
        )
        fetch(
            f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&submit=submit+id",
            CACHE / "simbad" / f"harvard_tic_{tic}.html",
            timeout=30,
        )
        fetch(
            f"http://tessebs.villanova.edu/{tic}",
            CACHE / "pages" / f"villanova_{tic}.html",
            timeout=25,
        )

    full = [
        ("J/MNRAS/455/4136/table1", "borkovits2016_full"),
        ("J/MNRAS/485/2562/table1", "hajdu2019_full"),
        ("J/ApJS/259/66/table1", "kostov2022_full"),
        ("J/A+A/670/A75/table1", "czavalinga2023_full"),
        ("J/MNRAS/520/2386/table2", "rowan2023_t2"),
        ("J/MNRAS/520/2386/table3", "rowan2023_t3"),
        ("J/MNRAS/520/2386/table4", "rowan2023_t4"),
        ("J/ApJS/259/50/table1", "shi2022_full"),
        ("J/MNRAS/527/3995/table1", "kostov2024_full"),
        ("J/AJ/171/29/table2", "kostov2026_t2"),
    ]
    for source, name in full:
        url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&-out.max=unlimited"
        dest = CACHE / "vizier" / f"{name}.tsv"
        fetch(url, dest, timeout=90)
        grep_file(dest)

    papers = [
        ("https://arxiv.org/html/2612.32025", "islam_2612.32025.html"),
        ("https://arxiv.org/pdf/2612.32025", "islam_2612.32025.pdf"),
        ("https://arxiv.org/html/2612.07386", "damerdji_2612.07386.html"),
        ("https://arxiv.org/pdf/2612.07386", "damerdji_2612.07386.pdf"),
        ("https://arxiv.org/html/2612.04293", "dr4_multiplicity.html"),
        ("https://arxiv.org/abs/2612.32025", "islam_abs.html"),
        ("https://arxiv.org/abs/2612.07386", "damerdji_abs.html"),
        ("https://export.arxiv.org/api/query?id_list=2612.32025,2612.07386,2612.04293", "dr4_ids.xml"),
    ]
    for url, name in papers:
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=60)
        if dest.suffix in {".html", ".xml"}:
            grep_file(dest)

    ads('full:"TYC 5957-01136-1" OR full:"TYC 5957-1136-1"', "tyc_490")
    ads('full:"TYC 2782-01723-1" OR full:"TYC 2782-1723-1"', "tyc_194")
    ads('full:"TYC 2309-00975-1" OR full:"TYC 2309-975-1"', "tyc_635")
    ads('full:"TYC 1518-00913-1" OR full:"TYC 1518-913-1"', "tyc_258")
    ads('full:"TYC 3277-01057-1" OR full:"TYC 3277-1057-1"', "tyc_354")
    ads('full:"TYC 3684-00992-1" OR full:"TYC 3684-992-1"', "tyc_241")
    ads('abs:"2939349074769032064" OR identifier:"Gaia DR3 2939349074769032064"', "gaiaid_490")
    ads('abs:"379790149667277824" OR identifier:"Gaia DR3 379790149667277824"', "gaiaid_194")
    ads('full:"2MASS J06444308-1929136"', "tm_490")
    ads('full:"2MASS J00131520+3834498"', "tm_194")
    ads('year:2022-2024 AND abs:"Gaia DR3" AND (abs:"SB1" OR abs:"spectroscopic binary") AND abs:catalogue', "dr3_sb1_cat", rows=15)
    print("done harvard", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
