"""Resume missing positions, Gaia TAP, ADS Gaia, full tables. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
TICS = [
    "373241833",
    "351246771",
    "22042280",
    "152177726",
    "79180548",
    "380393525",
    "130734172",
    "92628769",
    "376904498",
]


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40:
        try:
            rec = json.loads(dest.read_text(encoding="utf-8"))
            if "error" not in rec:
                print("ADS", name, "skip", rec.get("numFound"), flush=True)
                return
        except json.JSONDecodeError:
            pass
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


def fetch(url: str, dest: Path, timeout: int = 40, force: bool = False) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not force and dest.exists() and dest.stat().st_size > 80:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140], flush=True)


def tap(sql: str, name: str) -> None:
    dest = CACHE / "gaia" / f"{name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 40:
        head = dest.read_text(encoding="utf-8", errors="replace")[:40]
        if head.startswith("{") or head.startswith("["):
            print("TAP", name, "skip", dest.stat().st_size, flush=True)
            return
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=70) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            dest.write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def vizier(source: str, extra: str, name: str, max_rows: str = "20") -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max={max_rows}"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=50)
    time.sleep(0.2)


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40, force=True)
    time.sleep(3.5)


def parse_exofop(path: Path) -> dict[str, str]:
    rec: dict[str, str] = {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return rec
    if isinstance(payload, list) and payload:
        payload = payload[0]
    if not isinstance(payload, dict):
        return rec
    names = str((payload.get("basic_info") or {}).get("star_names") or "")
    rec["names"] = names
    m = re.search(r"Gaia DR3 (\d+)", names)
    if m:
        rec["gaia_dr3"] = m.group(1)
    coords = payload.get("coordinates") or {}
    rec["ra"] = str(coords.get("ra") or "")
    rec["dec"] = str(coords.get("dec") or "")
    tmag = ((payload.get("photometry") or {}).get("tess") or {})
    if isinstance(tmag, dict):
        rec["tmag"] = str(tmag.get("TESS") or tmag.get("tess") or "")
    return rec


def chunks(items: list[str], n: int) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def grep_file(path: Path, needles: list[str]) -> None:
    if not path.exists():
        print("GREP", path.name, "missing", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in needles if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def main() -> None:
    print("start resume", flush=True)
    stars = []
    for tic in TICS:
        dest = CACHE / "exofop" / f"tic{tic}.json"
        if not dest.exists() or dest.stat().st_size < 80:
            fetch(
                f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
                dest,
                timeout=40,
                force=True,
            )
        rec = {"tic": tic}
        rec.update(parse_exofop(dest))
        vizier(
            "IV/39/tic82",
            f"ID={tic}&-out=ID,RAJ2000,DEJ2000,GAIA,TWOMASS,Tmag,TYC,UCAC4",
            f"ticout_{tic}",
        )
        stars.append(rec)
        print(
            "STAR",
            tic,
            rec.get("ra"),
            rec.get("dec"),
            rec.get("gaia_dr3"),
            (rec.get("names") or "")[:90],
            flush=True,
        )

    # Gaia cone if ExoFOP missed a star
    for s in stars:
        if s.get("gaia_dr3") or not s.get("ra"):
            continue
        ra, dec = s["ra"], s["dec"]
        tap(
            "SELECT TOP 3 source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source "
            f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.003)) "
            "ORDER BY phot_g_mean_mag",
            f"cone_{s['tic']}",
        )

    (CACHE / "stars.json").write_text(json.dumps(stars, indent=2), encoding="utf-8")
    gaia_ids = [s["gaia_dr3"] for s in stars if s.get("gaia_dr3")]
    print("gaia ids", len(gaia_ids), flush=True)

    for i, batch in enumerate(chunks(gaia_ids, 3)):
        ids = ",".join(batch)
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
            "radial_velocity, teff_gspphot, phot_variable_flag FROM gaiadr3.gaia_source "
            f"WHERE source_id IN ({ids})",
            f"dr3_src_{i}",
        )
        tap(
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
            f"WHERE source_id IN ({ids})",
            f"dr3_nss_{i}",
        )
        tap(
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            f"WHERE source_id IN ({ids})",
            f"dr3_eb_{i}",
        )
        tap(
            "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
            f"WHERE source_id IN ({ids})",
            f"dr3_class_{i}",
        )
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
            f"WHERE source_id IN ({ids})",
            f"dr4_src_{i}",
        )
        tap(
            "SELECT source_id, solution_type, period, eccentricity, inclination "
            "FROM gaiadr4.nss_two_body_orbit "
            f"WHERE source_id IN ({ids})",
            f"dr4_nss_{i}",
        )
        tap(
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            f"WHERE source_id IN ({ids})",
            f"dr4_eb_{i}",
        )
        tap(
            "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
            f"WHERE source_id IN ({ids})",
            f"dr4_acc_{i}",
        )

    if gaia_ids:
        ids = ",".join(gaia_ids)
        tap(
            "SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro "
            f"WHERE source_id IN ({ids})",
            "dr3_nls",
        )
        tap(
            "SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro "
            f"WHERE source_id IN ({ids})",
            "dr4_nls",
        )
        tap(
            "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
            f"WHERE source_id IN ({ids})",
            "dr3_acc",
        )

    needles = [s["tic"] for s in stars] + [s.get("gaia_dr3") or "" for s in stars]
    needles = [n for n in needles if n]

    for s in stars:
        tic = s["tic"]
        gaia = s.get("gaia_dr3") or ""
        ra = s.get("ra") or ""
        dec = s.get("dec") or ""
        if ra and dec:
            cone = f"-c={ra}%20{dec}&-c.rs=30"
            vizier("B/vsx/vsx", cone, f"vsx_{tic}")
            vizier("II/366/catv2021", cone, f"asassn_{tic}")
            vizier("B/gcvs/gcvs_cat", cone, f"gcvs_{tic}")
            vizier("B/wds/wds", cone, f"wds_{tic}")
            vizier("B/sb9/main", cone, f"sb9_{tic}")
            vizier("J/AJ/156/241/table4", cone, f"atlas_{tic}")
            vizier("J/MNRAS/455/4136/table2", f"-c={ra}%20{dec}&-c.rs=20", f"kepler_{tic}")
            vizier("J/MNRAS/485/2562", f"-c={ra}%20{dec}&-c.rs=20", f"ogle_{tic}")
            vizier("J/ApJS/259/66", f"-c={ra}%20{dec}&-c.rs=20", f"tgv_{tic}")
            vizier("J/MNRAS/527/3995", f"-c={ra}%20{dec}&-c.rs=20", f"k2024_{tic}")
            vizier("J/MNRAS/520/2386", f"-c={ra}%20{dec}&-c.rs=20", f"rowan_{tic}")
            vizier("J/ApJS/249/31", f"-c={ra}%20{dec}&-c.rs=20", f"lamost_{tic}")
            vizier("J/ApJS/254/10", f"-c={ra}%20{dec}&-c.rs=20", f"wuma_{tic}")
            fetch(
                f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}",
                CACHE / "simbad" / f"cds_tic_{tic}.html",
                timeout=25,
            )
        if gaia:
            vizier("I/355/gaiadr3", f"Source={gaia}", f"gaia_dr3_{tic}")
            vizier("I/358/veb", f"Source={gaia}", f"gaia_veb_{tic}")
            vizier("I/357", f"Source={gaia}", f"i357_{tic}")
            vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"czav_{tic}")
            ads(f'full:"{gaia}"', f"gaia_{tic}")
            arxiv(f'all:"{gaia}"', f"gaia_{tic}")
        arxiv(f'all:"{tic}"', f"tic_{tic}")

    full = [
        ("J/ApJS/259/66/table1", "kostov2022_full"),
        ("J/A+A/670/A75/table1", "czavalinga2023_full"),
        ("J/ApJS/259/50/table1", "shi2022_full"),
        ("J/AJ/171/29/table2", "kostov2026_t2"),
        ("J/MNRAS/527/3995/table1", "kostov2024_full"),
    ]
    for source, name in full:
        dest = CACHE / "vizier" / f"{name}.tsv"
        url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&-out.max=unlimited"
        fetch(url, dest, timeout=90)
        grep_file(dest, needles)

    papers = [
        ("https://arxiv.org/html/2612.32025", "islam_2612.32025.html"),
        ("https://arxiv.org/html/2612.07386", "damerdji_2612.07386.html"),
        ("https://arxiv.org/html/2612.04293", "dr4_multiplicity.html"),
        ("https://export.arxiv.org/api/query?id_list=2612.32025,2612.07386,2612.04293", "dr4_ids.xml"),
    ]
    for url, name in papers:
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=60)
        if dest.suffix in {".html", ".xml"}:
            grep_file(dest, needles)

    print("done resume", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
