"""First-wave lookups for 19-grok-a3-seven-hidden. ADS_TOKEN never printed."""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "simbad", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = [
    "63562828",
    "232530517",
    "258090106",
    "194386142",
    "49086824",
    "241124870",
    "28006159",
    "354158980",
    "39718089",
]
CSV = Path(r".\teams\claude\shared\speed_leads_without_gaia_orbit.csv")


def load_stars() -> list[dict[str, str]]:
    want = set(TICS)
    out = []
    with CSV.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["tic"] in want:
                out.append(row)
    if len(out) != 9:
        raise SystemExit(f"expected 9 stars, got {len(out)}")
    return out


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


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40)
    time.sleep(3.0)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=35)
    time.sleep(0.25)


def chunks(items: list[str], n: int) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def main() -> None:
    print("start seven_hidden", flush=True)
    stars = load_stars()
    (CACHE / "stars.json").write_text(json.dumps(stars, indent=2), encoding="utf-8")
    gaia_ids = [s["gaia_dr4"] for s in stars]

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

    for s in stars:
        tic = s["tic"]
        gaia = s["gaia_dr4"]
        ra = s["ra"]
        dec = s["dec"]
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
        )
        fetch(
            f"https://www.aavso.org/vsx/index.php?view=api.object&ident=TIC+{tic}&format=json",
            CACHE / "vsx" / f"tic{tic}.json",
            timeout=25,
        )
        vizier("B/vsx/vsx", f"-c={ra} {dec}&-c.rs=30", f"vsx_{tic}")
        vizier("II/366/catv2021", f"-c={ra} {dec}&-c.rs=30", f"asassn_{tic}")
        vizier("B/gcvs/gcvs_cat", f"-c={ra} {dec}&-c.rs=30", f"gcvs_{tic}")
        vizier("B/wds/wds", f"-c={ra} {dec}&-c.rs=30", f"wds_{tic}")
        vizier("B/sb9/main", f"-c={ra} {dec}&-c.rs=30", f"sb9_{tic}")
        vizier("IV/39/tic82", f"ID={tic}", f"tic_{tic}")
        vizier("I/355/gaiadr3", f"Source={gaia}", f"gaia_dr3_{tic}")
        vizier("I/358/veb", f"Source={gaia}", f"gaia_veb_{tic}")
        vizier("J/MNRAS/455/4136", f"-c={ra} {dec}&-c.rs=20", f"kepler_etv_{tic}")
        vizier("J/MNRAS/485/2562", f"-c={ra} {dec}&-c.rs=20", f"ogle_etv_{tic}")
        vizier("J/ApJS/259/66", f"-c={ra} {dec}&-c.rs=20", f"tess_tgv_{tic}")
        vizier("J/ApJS/258/16", f"TIC={tic}", f"prsa_{tic}")
        vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"czav_{tic}")
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=tsv&query="
            + urllib.parse.quote(
                "SELECT TOP 8 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), "
                f"CIRCLE('ICRS', {ra}, {dec}, 0.01))=1"
            ),
            CACHE / "simbad" / f"cone_{tic}.tsv",
            timeout=25,
        )
        ads(f'full:"{tic}" OR identifier:"TIC {tic}"', f"tic_{tic}")
        ads(f'full:"{gaia}"', f"gaia_{tic}")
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
    print("done seven_hidden", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
