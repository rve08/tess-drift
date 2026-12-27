"""Last lookups for 35-grok-novelty-eight. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_twelve"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
GAIA = [s["gaia_dr3"] for s in STARS]


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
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


def tap(sql: str, name: str) -> bool:
    dest = CACHE / "gaia" / f"{name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
        print("TAP", name, "skip", flush=True)
        return True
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
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 3)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 10) -> None:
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


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 6}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40)
    time.sleep(3.0)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def main() -> None:
    print("start novelty_twelve_last", flush=True)
    ids = ",".join(GAIA)
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
        "radial_velocity, teff_gspphot, phot_variable_flag FROM gaiadr3.gaia_source "
        "WHERE source_id IN (5947022175748224768,4632931233072288896,5194562975131598208)",
        "dr3_src_2",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        "WHERE source_id IN (5947022175748224768,4632931233072288896,5194562975131598208)",
        "dr4_src_2",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (3042596102832555648,5303294470289151104,6004020789809996032)",
        "dr4_acc_1",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        "dr3_acc",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr4_nss_full",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro "
        f"WHERE source_id IN ({ids})",
        "dr4_nls",
    )

    papers = [
        ("https://ar5iv.labs.arxiv.org/html/2308.07856", "kostov2024_ar5iv.html"),
        ("https://arxiv.org/html/2308.07856", "kostov2024.html"),
        ("https://arxiv.org/pdf/2308.07856", "kostov2024.pdf"),
        ("https://ar5iv.labs.arxiv.org/html/2210.06486", "rowan2023.html"),
        ("https://arxiv.org/html/2210.06486", "rowan2023_arxiv.html"),
        ("https://ar5iv.labs.arxiv.org/html/2612.32025", "islam_2612.32025.html"),
        ("https://ar5iv.labs.arxiv.org/html/2612.07386", "damerdji_2612.07386.html"),
        ("https://ar5iv.labs.arxiv.org/html/2612.04293", "gaia_2612.04293.html"),
        ("https://ar5iv.labs.arxiv.org/html/2612.04623", "arenou_2612.04623.html"),
        ("https://ui.adsabs.harvard.edu/abs/2020AJ....160..83S/abstract", "shappee_abs.html"),
        ("https://ui.adsabs.harvard.edu/abs/2017MNRAS.469.3688D/abstract", "drake_abs.html"),
        ("https://ui.adsabs.harvard.edu/abs/2024MNRAS.527.3995K/abstract", "kostov2024_abs.html"),
        ("https://ui.adsabs.harvard.edu/abs/2023MNRAS.520.2386R/abstract", "rowan2023_abs.html"),
    ]
    for url, name in papers:
        fetch(url, CACHE / "pages" / name, timeout=60)

    vizier("J/MNRAS/527/3995/targets", "TIC=202664216", "k2024_t_202664216")
    vizier("J/MNRAS/527/3995/targets", "TIC=127011022", "k2024_t_127011022")
    vizier("J/MNRAS/520/2386/extrap", "TIC=187663930", "rowan_tic_187663930")

    names = {
        "353265013": ['"Gaia DR3 4516908390991003904"', '"2MASS J19150808+2036485"'],
        "190498704": ['"ASAS J085344-3953.3"', '"ASASSN-V J085344.36-395316.9"', '"2MASS J08534437-3953171"'],
        "45813458": ['"SSS_J095751.4-395550"', '"CRTS J095751.4-395550"', '"ASASSN-V J095751.56-395551.1"'],
        "32304746": ['"ASAS J074935-0801.6"', '"BD-07 2203"', '"TYC 5411-398-1"'],
        "144637761": ['"ASAS J151901-4219.8"', '"TYC 7830-84-1"', '"ASASSN-V J151901.01-421949.5"'],
        "122501841": ['"ASAS J085445-5914.4"', '"TYC 8594-2495-1"', '"ASASSN-V J085445.20-591422.7"'],
        "390299306": ['"WISE J175744.9-505733"', '"2MASS J17574490-5057336"'],
        "50492743": ['"ASAS J022917-7745.3"', '"TYC 9353-516-1"', '"ASASSN-V J022917.55-774521.1"'],
        "278520683": ['"ASASSN-V J080401.35-824006.3"', '"TYC 9506-1637-1"', '"ASASSN-V J080401.44-824006.2"'],
        "127011022": ['"TGV-102"', '"ASASSN-V J074601.35-252817.9"', '"2MASS J07460146-2528182"'],
        "187663930": ['"ASASSN-V J072304.90-110043.5"', '"ASASSN-V J072304.97-110042.9"', '"2MASS J07230489-1100435"'],
        "202664216": ['"TGV-119"', '"2MASS J00301812+5338327"', '"Gaia DR3 416537374463489664"'],
    }
    for tic, qs in names.items():
        for i, q in enumerate(qs):
            ads(f"full:{q}", f"name_{tic}_{i}")
        arxiv(f'all:"{STARS[[s["tic"] for s in STARS].index(tic)]["gaia_dr3"]}"', f"gaia_{tic}")

    for tic in ("353265013", "190498704", "390299306", "127011022", "202664216"):
        fetch(
            f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&submit=submit+id",
            CACHE / "simbad" / f"harvard_tic_{tic}.html",
            timeout=45,
        )
        fetch(
            f"https://simbad.u-strasbg.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"strasbg_tic_{tic}.txt",
            timeout=30,
        )

    for s in STARS:
        tic = s["tic"]
        ra, dec = s["ra"], s["dec"]
        vizier("II/264/asas3", f"-c={ra}%20{dec}&-c.rs=20", f"asas3_{tic}")
        vizier("J/ApJS/249/18/table2", f"-c={ra}%20{dec}&-c.rs=20", f"ztf_{tic}")

    print("done novelty_twelve_last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
