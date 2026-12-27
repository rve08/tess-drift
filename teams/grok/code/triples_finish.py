"""Finish Gaia/VSX/Czavalinga/ADS lookups for 9-novelty-triples. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triples"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS = (
    "1931502219567603456,458889050537771648,3095637127870898688,"
    "2083748708463645952,2061233871414590208"
)


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author", "rows": 15, "start": 0}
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
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120])
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")


def main() -> None:
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({IDS})",
        "dr3_source_all",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({IDS})",
        "dr4_source_all",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({IDS})",
        "dr3_nss_all",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({IDS})",
        "dr4_nss_all",
    )
    tap(
        "SELECT source_id, nss_solution_type "
        f"FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ({IDS})",
        "dr3_acc_all",
    )

    pages = {
        "vsx_155.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=346.04016+42.18781&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_445.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=36.22455+58.15429&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_278.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=307.50364+48.60706&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_bvcmi_cone.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=119.68825+5.62328&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_v498_cone.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=305.79512+39.16233&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "cza_155.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/670/A75&GaiaDR3=1931502219567603456&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_445.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/670/A75&GaiaDR3=458889050537771648&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_bvcmi.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/670/A75&GaiaDR3=3095637127870898688&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_278.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/670/A75&GaiaDR3=2083748708463645952&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_v498.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/670/A75&GaiaDR3=2061233871414590208&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "asassn_155.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catalogue&-c=346.04016+42.18781&-c.rs=30&-out.max=5",
        "arxiv_bvcmi.xml": "http://export.arxiv.org/api/query?search_query=all:%22BV+CMi%22&start=0&max_results=5",
        "arxiv_321.xml": "http://export.arxiv.org/api/query?search_query=all:321147653&start=0&max_results=5",
        "arxiv_278.xml": "http://export.arxiv.org/api/query?search_query=all:278352276&start=0&max_results=5",
        "arxiv_139.xml": "http://export.arxiv.org/api/query?search_query=all:13968858&start=0&max_results=5",
    }
    for name, url in pages.items():
        fetch(url, CACHE / "pages" / name)
        time.sleep(0.45)

    ads('object:"BV CMi"', "obj_bvcmi")
    ads('abs:"BV CMi"', "abs_bvcmi")
    ads('full:"BV CMi"', "full_bvcmi")
    ads('full:"HIP 38987"', "full_hip38987")
    ads('full:"1931502219567603456"', "full_gaia155")
    ads('full:"458889050537771648"', "full_gaia445")
    ads('full:"3095637127870898688"', "full_gaiabv")
    ads('full:"2083748708463645952"', "full_gaia278")
    ads('full:"2061233871414590208"', "full_gaiav498")
    ads('title:"V498 Cygni"', "title_v498ni_retry")
    ads("arXiv:2202.05790", "arxiv_k22")
    ads("arXiv:2511.07554", "arxiv_maj")
    ads('author:Rappaport year:2023-2026 eclipsing triple', "rappaport")
    ads('author:Borkovits year:2023-2026 TIC', "borkovits")
    ads('author:Mitnyan year:2023-2026', "mitnyan")


if __name__ == "__main__":
    main()
