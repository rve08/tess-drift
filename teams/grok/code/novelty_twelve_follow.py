"""Fill Gaia, TIC, SIMBAD, ADS gaps for 35-grok-novelty-eight. ADS_TOKEN never printed."""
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
CACHE = ROOT / "cache" / "novelty_twelve"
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


def fetch(url: str, dest: Path, timeout: int = 40) -> bool:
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
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.7)
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 12) -> None:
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


def parse_exofop(path: Path) -> dict[str, str]:
    rec: dict[str, str] = {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list) and payload:
        payload = payload[0]
    names = str((payload.get("basic_info") or {}).get("star_names") or "")
    rec["names"] = names
    m = re.search(r"Gaia DR3 (\d+)", names)
    if m:
        rec["gaia_dr3"] = m.group(1)
    m = re.search(r"Gaia DR2 (\d+)", names)
    if m:
        rec["gaia_dr2"] = m.group(1)
    coords = payload.get("coordinates") or {}
    rec["ra"] = str(coords.get("ra") or "")
    rec["dec"] = str(coords.get("dec") or "")
    return rec


def chunks(items: list[str], n: int) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def tsv_has_data(path: Path) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return False
    rows = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    started = False
    for ln in rows:
        if ln.startswith("-"):
            started = True
            continue
        if started and ln.strip():
            return True
    return False


def main() -> None:
    print("start novelty_twelve_follow", flush=True)
    stars = []
    for tic in TICS:
        rec = {"tic": tic}
        rec.update(parse_exofop(CACHE / "exofop" / f"tic{tic}.json"))
        stars.append(rec)
        print("STAR", tic, rec.get("gaia_dr3"), rec.get("gaia_dr2"), flush=True)
    (CACHE / "stars.json").write_text(json.dumps(stars, indent=2), encoding="utf-8")

    gaia_ids = [s["gaia_dr3"] for s in stars if s.get("gaia_dr3")]
    extra_dr2 = [
        s["gaia_dr2"]
        for s in stars
        if s.get("gaia_dr2") and s.get("gaia_dr2") != s.get("gaia_dr3")
    ]
    print("GAIA_IDS", len(gaia_ids), "DR2_DIFF", extra_dr2, flush=True)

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
        tap(
            "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
            f"WHERE source_id IN ({ids})",
            "dr4_nss_all",
        )

    if extra_dr2:
        ids = ",".join(extra_dr2)
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star "
            f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
            "dr3_src_dr2id",
        )
        tap(
            "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
            f"WHERE source_id IN ({ids})",
            "dr4_nss_dr2id",
        )

    for s in stars:
        tic = s["tic"]
        gaia = s.get("gaia_dr3") or ""
        ra = s.get("ra") or ""
        dec = s.get("dec") or ""
        tic_path = CACHE / "vizier" / f"tic_{tic}.tsv"
        if not tsv_has_data(tic_path):
            vizier("IV/39/tic82", f"TIC={tic}", f"tic_{tic}")
            if not tsv_has_data(tic_path):
                vizier("IV/38/tic", f"TIC={tic}", f"tic8_{tic}")
        if gaia:
            vizier("I/355/gaiadr3", f"Source={gaia}", f"gaia_dr3_{tic}")
            vizier("I/358/veb", f"Source={gaia}", f"gaia_veb_{tic}")
            vizier("I/357", f"Source={gaia}", f"i357_{tic}")
            vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"czav_{tic}")
            ads(f'full:"{gaia}"', f"gaia_{tic}")
            fetch(
                f"https://simbad.harvard.edu/simbad/sim-id?Ident=Gaia+DR3+{gaia}&submit=submit+id",
                CACHE / "simbad" / f"harvard_gaia_{tic}.html",
                timeout=30,
            )
        harvard = CACHE / "simbad" / f"harvard_tic_{tic}.html"
        if not harvard.exists() or harvard.read_text(encoding="utf-8", errors="replace").startswith(
            ("HTTPError", "URLError", "Timeout")
        ):
            fetch(
                f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&submit=submit+id",
                harvard,
                timeout=35,
            )
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"tic_{tic}.txt",
            timeout=25,
        )
        cone_html = CACHE / "pages" / f"asassn_cone_{tic}.html"
        if ra and dec and (
            not cone_html.exists()
            or cone_html.read_text(encoding="utf-8", errors="replace").startswith(
                ("HTTPError", "URLError", "Timeout")
            )
        ):
            fetch(
                f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0",
                cone_html,
                timeout=30,
            )
        ads(f'object:"TIC {tic}"', f"obj_tic_{tic}")
        if gaia:
            ads(f'object:"Gaia DR3 {gaia}"', f"obj_gaia_{tic}")

    print("done novelty_twelve_follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
