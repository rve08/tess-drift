"""ADS/arXiv/Gaia/ExoFOP/VSX searches for 6-dark-stars-novelty. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark"
for sub in ("ads", "arxiv", "gaia", "exofop", "vsx", "pages"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author", "rows": 20, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 45) -> None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            code = resp.status
        dest.write_bytes(body)
        print("GET", dest.name, code, len(body))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, body[:220].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print("TAP", name, "FAIL", last)


def main() -> None:
    ads_queries = [
        ('title:"Detection of delta Scuti Pulsators in the Eclipsing Binaries Observed by TESS"', "control_chen"),
        ('full:"158631654"', "full_158631654"),
        ('full:"129269311"', "full_129269311"),
        ('full:"KIC 6936699"', "full_kic6936699"),
        ('full:"KIC6936699"', "full_kic6936699b"),
        ('identifier:"KIC 6936699"', "id_kic6936699"),
        ('full:"2102510053312028928"', "full_gaia158"),
        ('full:"5600387288122406144"', "full_gaia129"),
        ('abs:"KIC 6936699"', "abs_kic6936699"),
        ("arXiv:2512.20087", "arxiv_2512"),
        ("arXiv:2612.32025", "arxiv_2612"),
        ('title:"white dwarf" eclipsing binary triple', "wd_triple"),
        ('abs:"white dwarf" abs:eclipsing abs:triple', "wd_triple_abs"),
        ('abs:"neutron star" abs:eclipsing abs:triple', "ns_triple_abs"),
    ]
    for q, name in ads_queries:
        ads(q, name)

    arxiv_qs = [
        "all:158631654",
        "all:129269311",
        'all:"KIC 6936699"',
        "all:2102510053312028928",
        "all:5600387288122406144",
        "id:2512.20087",
        "id:2612.32025",
    ]
    summary = []
    for q in arxiv_qs:
        url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": 0, "max_results": 5}
        )
        dest = CACHE / "arxiv" / (q.replace(":", "_").replace('"', "").replace(" ", "_") + ".xml")
        fetch(url, dest)
        summary.append({"q": q, "file": dest.name, "bytes": dest.stat().st_size})
        time.sleep(0.4)
    (CACHE / "arxiv" / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    for tic in ("158631654", "129269311"):
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"{tic}.json",
        )

    ids = "2102510053312028928,5600387288122406144"
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
        "dr3_source",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",
        "dr4_source",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr3_nss",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr4_nss",
    )

    pages = {
        "arxiv_2512_abs.html": "https://arxiv.org/abs/2512.20087",
        "arxiv_2512_html.html": "https://arxiv.org/html/2512.20087",
        "arxiv_2612_abs.html": "https://arxiv.org/abs/2612.32025",
        "arxiv_2612_html.html": "https://arxiv.org/html/2612.32025",
        "villanova_158.html": "https://tessebs.villanova.edu/158631654",
        "villanova_129.html": "https://tessebs.villanova.edu/129269311",
        "kepler_eb.html": "http://keplerebs.villanova.edu/overview/?k=6936699",
        "github_158.html": "https://github.com/search?q=158631654&type=repositories",
        "github_kic.html": "https://github.com/search?q=KIC+6936699&type=repositories",
        "zenodo_158.json": "https://zenodo.org/api/records?q=158631654&size=5",
        "zenodo_kic.json": "https://zenodo.org/api/records?q=KIC%206936699&size=5",
        "vizier_vsx_kic.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=KIC%206936699&-out.max=5",
        "vizier_kepler_eb.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/141/83/table1&KIC=6936699&-out.max=5",
    }
    for name, url in pages.items():
        fetch(url, CACHE / "pages" / name)
        time.sleep(0.35)


if __name__ == "__main__":
    main()
