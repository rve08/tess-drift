"""Remaining novelty lookups for TIC 135917659. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_disc"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TIC = "135917659"
GAIA = "5404908173836312448"
RA = "150.6917"
DEC = "-52.3028"


def ads(q: str, name: str, rows: int = 20) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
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
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160], flush=True)


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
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


def main() -> None:
    print("start remain", flush=True)
    fetch(
        f"https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={RA}+{DEC}&-c.rs=30",
        CACHE / "vizier" / "vsx_cone_cds2.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={RA}+{DEC}&-c.rs=60&-out.max=20",
        CACHE / "vizier" / "vsx_cone_60.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/358/veb&Source=" + GAIA,
        CACHE / "vizier" / "gaia_dr3_veb_id.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/355/gaiadr3&Source=" + GAIA,
        CACHE / "vizier" / "gaia_dr3_src_id.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/156/241&-c={RA}%2B{DEC}&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "atlas2.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/MNRAS/485/961&-c={RA}%2B{DEC}&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "asassn_cat2.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366&-c={RA}%2B{DEC}&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "asassn_ii366.tsv",
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=tsv&query="
        + urllib.parse.quote(
            "SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {RA}, {DEC}, 0.01))=1"
        ),
        CACHE / "simbad" / "tap_cone.tsv",
    )
    fetch(
        "https://simbad.harvard.edu/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query="
        + urllib.parse.quote(f"SELECT main_id, ra, dec, otype FROM basic JOIN ident ON oidref = oid WHERE id = 'TIC {TIC}'"),
        CACHE / "simbad" / "tap_tic_harvard.json",
    )
    fetch(
        f"https://www.aavso.org/vsx/index.php?view=api.object&ident=TIC+{TIC}&format=json",
        CACHE / "vsx" / "tic.json",
    )
    fetch(
        "https://zenodo.org/api/records?q=135917659&size=5",
        CACHE / "pages" / "zenodo_tic.json",
    )
    fetch(
        "https://zenodo.org/api/records?q=5404908173836312448&size=5",
        CACHE / "pages" / "zenodo_gaia.json",
    )
    fetch(
        "https://arxiv.org/html/2507.19594v3",
        CACHE / "pages" / "arxiv_2507.19594v3.html",
    )

    tap(
        "SELECT source_id, best_class_name, best_class_score FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id = {GAIA}",
        "dr3_class",
    )
    tap(
        f"SELECT source_id, phot_variable_flag FROM gaiadr3.gaia_source WHERE source_id = {GAIA}",
        "dr3_varflag",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id = {GAIA}",
        "dr4_nss_full",
    )

    ads('full:"ASASSN-V J100246.00-521810.3" OR abs:"J100246.00-521810.3"', "asassn_name")
    ads('full:"GDS_J1002463-521810" OR full:"GDS J1002463-521810"', "gds")
    ads('full:"J10024601-5218100" OR full:"2MASS J10024601-5218100"', "twomass")
    ads('full:"UCAC4 189-039692" OR full:"WISE J100246.01-521810.1"', "ucac_wise")
    ads("citations(bibcode:2026OJAp....956224J)", "cite_19594_pub")
    ads("citations(bibcode:2025OJAp....8E.114F)", "cite_03080_pub")
    ads("citations(bibcode:2025arXiv250719594J)", "cite_19594_arxiv")
    ads("citations(bibcode:2025arXiv250703080F)", "cite_03080_arxiv")
    ads('full:"2507.19594" OR identifier:2507.19594', "arxiv_ids_full")
    ads(
        'year:2026 AND (abs:disc OR abs:disk OR abs:dipper) AND (abs:"Gaia DR4" OR abs:"ASAS-SN") AND (abs:eclipse OR abs:eclipsing OR abs:occult)',
        "dr4_disc_2026_wide",
        rows=30,
    )
    ads('full:"100246" AND full:"521810"', "coord_digits")
    ads('abs:"Epsilon Aurigae" AND year:2026', "eps_aur_2026")
    ads('title:"ASAS-SN Catalog of Variable Stars" AND year:2018-2021', "asassn_cat_papers")
    ads('full:"GDS_J" AND full:"ASAS-SN"', "gds_meaning")

    arxiv('all:"ASASSN-V J100246.00-521810.3"', "asassn_name")
    arxiv('all:"J10024601-5218100"', "twomass")
    arxiv('all:"GDS_J1002463-521810"', "gds")
    arxiv('all:"100246.00-521810"', "coord_name")
    print("done remain", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
