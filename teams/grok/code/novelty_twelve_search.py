"""First-wave lookups for 35-grok-novelty-eight. ADS_TOKEN never printed."""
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
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "simbad", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
TICS = [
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
]


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40 and "error" not in dest.read_text(encoding="utf-8", errors="replace")[:80]:
        print("ADS", name, "skip", flush=True)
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


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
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


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40)
    time.sleep(3.0)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=35)
    time.sleep(0.2)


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
    basic = payload.get("basic_info") or payload.get("coordinates") or {}
    if isinstance(basic, dict):
        rec["ra"] = str(basic.get("ra") or basic.get("RA") or "")
        rec["dec"] = str(basic.get("dec") or basic.get("Dec") or "")
        rec["gaia"] = str(basic.get("gaia_id") or basic.get("gaia") or "")
        rec["tmag"] = str(basic.get("tess_mag") or basic.get("Tmag") or "")
    for key in ("coordinates", "basic_info"):
        block = payload.get(key)
        if isinstance(block, dict):
            rec["ra"] = rec.get("ra") or str(block.get("ra") or "")
            rec["dec"] = rec.get("dec") or str(block.get("dec") or "")
    return rec


def parse_tic_tsv(path: Path) -> dict[str, str]:
    rec: dict[str, str] = {}
    if not path.exists():
        return rec
    text = path.read_text(encoding="utf-8", errors="replace")
    rows = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    if len(rows) < 4:
        return rec
    header = rows[0].split("\t")
    data = None
    for ln in rows[1:]:
        if ln.startswith("-") or ln.lower().startswith("deg"):
            continue
        parts = ln.split("\t")
        if parts and parts[0].strip().isdigit():
            data = parts
            break
    if not data:
        return rec
    cols = {header[i]: data[i] if i < len(data) else "" for i in range(len(header))}
    rec["ra"] = (cols.get("RAJ2000") or cols.get("_RAJ2000") or "").strip()
    rec["dec"] = (cols.get("DEJ2000") or cols.get("_DEJ2000") or "").strip()
    rec["gaia"] = (cols.get("GAIA") or cols.get("Gaia") or "").strip()
    rec["tmag"] = (cols.get("Tmag") or "").strip()
    rec["twomass"] = (cols.get("TWOMASS") or cols.get("2MASS") or "").strip()
    return rec


def chunks(items: list[str], n: int) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def main() -> None:
    print("start novelty_twelve", flush=True)
    stars = []
    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
            timeout=40,
        )
        vizier("IV/39/tic82", f"ID={tic}", f"tic_{tic}")
        rec = {"tic": tic}
        rec.update(parse_tic_tsv(CACHE / "vizier" / f"tic_{tic}.tsv"))
        exo = parse_exofop(CACHE / "exofop" / f"tic{tic}.json")
        rec["ra"] = rec.get("ra") or exo.get("ra") or ""
        rec["dec"] = rec.get("dec") or exo.get("dec") or ""
        rec["gaia_dr3"] = rec.get("gaia") or exo.get("gaia") or ""
        rec["tmag"] = rec.get("tmag") or exo.get("tmag") or ""
        stars.append(rec)
        print("STAR", tic, "ra", rec["ra"], "dec", rec["dec"], "gaia", rec["gaia_dr3"], flush=True)

    (CACHE / "stars.json").write_text(json.dumps(stars, indent=2), encoding="utf-8")
    gaia_ids = [s["gaia_dr3"] for s in stars if s.get("gaia_dr3")]
    print("GAIA_IDS", len(gaia_ids), flush=True)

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

    for s in stars:
        tic = s["tic"]
        gaia = s.get("gaia_dr3") or ""
        ra = s.get("ra") or ""
        dec = s.get("dec") or ""
        fetch(
            f"https://www.aavso.org/vsx/index.php?view=api.object&ident=TIC+{tic}&format=json",
            CACHE / "vsx" / f"tic{tic}.json",
            timeout=25,
        )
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
                f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0",
                CACHE / "pages" / f"asassn_cone_{tic}.html",
                timeout=30,
            )
            fetch(
                f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
                CACHE / "simbad" / f"tic_{tic}.txt",
                timeout=25,
            )
            fetch(
                f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&submit=submit+id",
                CACHE / "simbad" / f"harvard_tic_{tic}.html",
                timeout=25,
            )
        vizier("J/ApJS/258/16", f"TIC={tic}", f"prsa_{tic}")
        vizier("J/AJ/171/29/table2", f"TIC={tic}", f"k2026_{tic}")
        vizier("J/ApJS/259/66/table1", f"TIC={tic}", f"k2022tic_{tic}")
        if gaia:
            vizier("I/355/gaiadr3", f"Source={gaia}", f"gaia_dr3_{tic}")
            vizier("I/358/veb", f"Source={gaia}", f"gaia_veb_{tic}")
            vizier("I/357", f"Source={gaia}", f"i357_{tic}")
            vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"czav_{tic}")
            ads(f'full:"{gaia}"', f"gaia_{tic}")
        ads(f'full:"{tic}" OR identifier:"TIC {tic}"', f"tic_{tic}")
        arxiv(f'all:"{tic}"', f"tic_{tic}")

    ads(
        'year:2026 AND (abs:"Gaia DR4" OR abs:"Gaia Data Release 4") AND (abs:triple OR abs:"third body" OR abs:ETV OR abs:"eclipse timing")',
        "dr4_triples_2026",
        rows=25,
    )
    ads(
        'year:2024-2026 AND (abs:LAMOST) AND (abs:eclipsing) AND (abs:triple OR abs:ETV OR abs:"third body")',
        "lamost_etv",
        rows=20,
    )
    ads(
        'year:2018-2026 AND (abs:"ASAS-SN") AND (abs:eclipsing) AND (abs:ETV OR abs:"eclipse timing" OR abs:triple)',
        "asassn_etv",
        rows=20,
    )
    print("done novelty_twelve", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
