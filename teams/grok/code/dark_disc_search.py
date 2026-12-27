"""First-wave novelty search for TIC 135917659 / job 19-grok-a2-dark-disc."""
from __future__ import annotations

import json
import os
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


def ensure() -> None:
    for name in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "vsx", "simbad", "asas"):
        (CACHE / name).mkdir(parents=True, exist_ok=True)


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
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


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


def arxiv(query: str, name: str) -> None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": 0, "max_results": 8}
    )
    fetch(url, CACHE / "arxiv" / f"{name}.xml")


def main() -> None:
    ensure()
    fetch(
        f"https://exofop.ipac.caltech.edu/tess/gototicid.php?target={TIC}",
        CACHE / "exofop" / f"tic{TIC}.json",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={RA}%2B{DEC}&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "vsx_cone.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c={RA}%2B{DEC}&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "asassn_cone.tsv",
    )
    fetch(
        f"https://asas-sn.osu.edu/variables?ra={RA}&dec={DEC}&radius=1&vmag_min=&vmag_max=&amplitude_min=&amplitude_max=&period_min=&period_max=&lksl_min=&lksl_max=&class_prob_min=&class_prob_max=&parallax_over_err_min=&parallax_over_err_max=&name=&sort_by=raj2000&sort_order=asc&show_non_periodic=true&show_without_class=true",
        CACHE / "pages" / "asassn_cone.html",
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{TIC}&output.format=ASCII",
        CACHE / "simbad" / "tic.txt",
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-coo?Coord={RA}+{DEC}&Radius=30&Radius.unit=arcsec&output.format=ASCII",
        CACHE / "simbad" / "cone.txt",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/264/var&-c={RA}%2B{DEC}&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "asas3_var.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/264&-c={RA}%2B{DEC}&-c.rs=30&-out.max=20",
        CACHE / "vizier" / "asas3.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&-c="
        + RA
        + "%2B"
        + DEC
        + "&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "gcvs_cone.tsv",
    )

    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, radial_velocity "
        f"FROM gaiadr3.gaia_source WHERE source_id = {GAIA}",
        "dr3_src",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id = {GAIA}",
        "dr3_nss",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id = {GAIA}",
        "dr3_eb",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        f"WHERE source_id = {GAIA}",
        "dr4_src",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id = {GAIA}",
        "dr4_nss",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id = {GAIA}",
        "dr4_eb",
    )

    ads(f'full:"{TIC}" OR abs:"{TIC}"', "tic")
    ads(f'full:"TIC {TIC}"', "tic_full")
    ads(f'full:"{GAIA}"', "gaia")
    ads("bibcode:2025arXiv250719594*", "jo_bib")
    ads("bibcode:2025arXiv250703080*", "jo2_bib")
    ads('arxiv:2507.19594', "arxiv_2507_19594")
    ads('arxiv:2507.03080', "arxiv_2507_03080")
    ads('citations(bibcode:2025arXiv250719594J)', "cite_19594")
    ads('citations(bibcode:2025arXiv250703080J)', "cite_03080")
    ads(
        'year:2026 AND abs:"Gaia DR4" AND (abs:disc OR abs:disk) AND (abs:eclipse OR abs:eclipsing)',
        "dr4_disc_2026",
    )
    ads(
        'abs:"Epsilon Aurigae" AND (abs:Gaia OR abs:TESS OR abs:"ASAS-SN") AND year:2024-2026',
        "eps_aur_recent",
    )
    ads('full:"long fade" AND full:"ASAS-SN"', "long_fade_asassn")
    ads('full:"big dipper" AND full:"ASAS-SN"', "big_dipper")

    arxiv(f'all:"{TIC}"', "tic")
    arxiv(f'all:"{GAIA}"', "gaia")
    arxiv("all:2507.19594", "id_19594")
    arxiv("all:2507.03080", "id_03080")

    fetch("https://arxiv.org/html/2507.19594", CACHE / "pages" / "arxiv_2507.19594.html")
    fetch("https://ar5iv.labs.arxiv.org/html/2507.19594", CACHE / "pages" / "ar5iv_2507.19594.html")
    fetch("https://arxiv.org/pdf/2507.19594.pdf", CACHE / "pages" / "arxiv_2507.19594.pdf")
    fetch("https://arxiv.org/e-print/2507.19594", CACHE / "arxiv" / "2507.19594.src")
    fetch("https://arxiv.org/html/2507.03080", CACHE / "pages" / "arxiv_2507.03080.html")
    fetch("https://ar5iv.labs.arxiv.org/html/2507.03080", CACHE / "pages" / "ar5iv_2507.03080.html")
    fetch("https://arxiv.org/pdf/2507.03080.pdf", CACHE / "pages" / "arxiv_2507.03080.pdf")
    fetch("https://arxiv.org/e-print/2507.03080", CACHE / "arxiv" / "2507.03080.src")
    fetch(
        "https://export.arxiv.org/api/query?id_list=2507.19594,2507.03080",
        CACHE / "arxiv" / "ids.xml",
    )


if __name__ == "__main__":
    main()
