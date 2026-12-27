"""Resume first-wave lookups for 19-grok-a4. Short stdout. ADS_TOKEN never printed."""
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
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "simbad", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
DISC = {
    "gaia": "427087807010098048",
    "ra": "9.490718",
    "dec": "60.373201",
}
TICS = ["458740670", "271186951", "414475823", "466187603", "29046597"]


def already(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 8:
        return False
    head = path.read_bytes()[:80].decode("utf-8", errors="replace")
    bad = (
        "Error",
        "FAIL",
        "HTTPError",
        "URLError",
        "Timeout",
        "timed out",
        "404",
        "InvalidURL",
        "RemoteDisconnected",
    )
    return not any(b in head for b in bad)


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


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if already(dest):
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
    if already(dest):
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


def vizier(source: str, extra: str, name: str) -> None:
    url = (
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source="
        + source
        + "&"
        + extra
        + "&-out.max=20"
    )
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml", timeout=40)
    time.sleep(3.0)


def main() -> None:
    print("start a4 resume", flush=True)
    gid = DISC["gaia"]
    ra = DISC["ra"]
    dec = DISC["dec"]
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
        "radial_velocity, phot_variable_flag FROM gaiadr3.gaia_source "
        f"WHERE source_id = {gid}",
        "disc_dr3_src",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        f"WHERE source_id = {gid}",
        "disc_dr4_src",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id = {gid}",
        "disc_dr3_nss",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id = {gid}",
        "disc_dr4_nss",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id = {gid}",
        "disc_dr3_eb",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id = {gid}",
        "disc_dr4_eb",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id = {gid}",
        "disc_dr3_class",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id = {gid}",
        "disc_dr4_acc",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro "
        f"WHERE source_id = {gid}",
        "disc_dr4_nls",
    )

    cone = f"-c={ra}%20{dec}&-c.rs=30"
    vizier("B/vsx/vsx", cone, "disc_vsx")
    vizier("II/366/catv2021", cone, "disc_asassn")
    vizier("B/gcvs/gcvs_cat", cone, "disc_gcvs")
    vizier("J/AJ/156/241/table4", cone, "disc_atlas")
    vizier("II/366/catv2021", f"-c={ra}%20{dec}&-c.rs=60", "disc_asassn60")
    vizier("I/355/gaiadr3", f"Source={gid}", "disc_gaia_dr3")
    vizier("I/358/veb", f"Source={gid}", "disc_veb")
    vizier("II/321/iphas2", cone, "disc_iphas")
    vizier("II/341/vphasp", cone, "disc_vphas")
    vizier("V/164/dr5", cone, "disc_lamost_dr5")
    vizier("V/153/dr7", cone, "disc_lamost_dr7")
    vizier("J/ApJS/249/18/table2", cone, "disc_ztf_chen")
    vizier("J/ApJS/249/18", cone, "disc_ztf_chen_parent")
    vizier("IV/39/tic82", cone, "disc_tic")
    vizier("I/357", f"Source={gid}", "disc_i357")
    fetch(
        f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0",
        CACHE / "pages" / "disc_asassn_cone.html",
        timeout=30,
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{gid}&output.format=ASCII",
        CACHE / "simbad" / "disc_gaia.txt",
        timeout=25,
    )
    fetch(
        f"https://simbad.harvard.edu/simbad/sim-coo?Coord={ra}+{dec}&Radius=1&Radius.unit=arcmin&submit=submit+query",
        CACHE / "simbad" / "disc_harvard.html",
        timeout=30,
    )
    fetch(
        f"https://simbad.u-strasbg.fr/simbad/sim-coo?Coord={ra}+{dec}&Radius=1&Radius.unit=arcmin&submit=submit+query",
        CACHE / "simbad" / "disc_strasbg.html",
        timeout=30,
    )

    ads(f'full:"{gid}" OR abs:"{gid}"', "disc_gaia")
    ads('full:"Gaia DR4 427087807010098048"', "disc_gaia_dr4name")
    ads(
        'year:2024-2026 AND (abs:IPHAS OR abs:VPHAS OR abs:LAMOST) AND (abs:"H-alpha" OR abs:Halpha OR abs:"H alpha") AND abs:eclipse',
        "halpha_surveys",
        rows=15,
    )
    ads('year:2024-2026 AND (abs:"dark disc" OR abs:"dark disk" OR abs:"circumbinary disc") AND abs:Gaia', "disc_papers", rows=15)
    arxiv(f'all:"{gid}"', "disc_gaia")
    arxiv('all:"240.4" AND all:Cassiopeia', "disc_240_cas")

    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
            timeout=30,
        )
        ads(f'full:"{tic}" OR identifier:"TIC {tic}"', f"tic_{tic}")
        vizier("IV/39/tic82", f"ID={tic}", f"tic_{tic}")
        arxiv(f'all:"{tic}"', f"tic_{tic}")

    ads(
        'year:2022-2026 AND (abs:Kostov OR abs:Zasche OR abs:Vaessen OR abs:Adam) AND (abs:quadruple OR abs:"2+2" OR abs:"four-star" OR abs:"eclipsing quadruple")',
        "quad_authors",
        rows=25,
    )
    ads(
        'year:2022-2026 AND (abs:TIC OR abs:quadruple) AND (abs:"outer period" OR abs:"outer orbit" OR abs:"mutual orbit")',
        "quad_outer",
        rows=20,
    )
    print("done a4 resume", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
