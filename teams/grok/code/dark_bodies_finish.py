"""Remaining catalogue and ADS lookups for 10-novelty-dark-bodies. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_bodies"
for sub in ("ads", "arxiv", "gaia", "pages", "zenodo", "vizier"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDIA = "https://vizier.idia.ac.za/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS_C = "6509024934249557376,2879521967035566208"
IDS_ALL = (
    "6509024934249557376,5546912746259067264,2029046561868052992,"
    "2879521967035566208,1920862417342740096,5331803947790932224"
)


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
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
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
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120], flush=True)
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")


def vizier(url: str, name: str) -> None:
    fetch(url, CACHE / "vizier" / name, timeout=70)
    time.sleep(0.4)


def main() -> None:
    ads('full:"HD 210572"', "full_hd210572")
    ads('full:"NSV 25852"', "full_nsv25852")
    ads('title:"V707 And"', "title_v707")
    ads('full:"V707 Andromedae"', "full_v707andromedae")
    ads('full:"6509024934249557376"', "full_gaia_dvgru")
    ads('full:"2879521967035566208"', "full_gaia_v707")
    ads('full:"HD 210572" AND (triple OR tertiary OR "third body" OR "white dwarf")', "full_hd210572_third")
    ads('title:"Pawar" AND year:2026-2027', "title_pawar")
    ads("arXiv:2211.05283", "arxiv_chen")
    ads("arXiv:1907.11927", "arxiv_mellon")
    ads('title:"Mass-Accreting Pulsating Components of Algols"', "title_mkrtichian")

    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({IDS_C})",
        "dr3_source_c",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({IDS_C})",
        "dr4_source_c",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({IDS_C})",
        "dr3_nss_c",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({IDS_C})",
        "dr4_nss_c",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({IDS_ALL})",
        "dr3_eb_all",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({IDS_ALL})",
        "dr4_eb_all",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS_ALL})",
        "dr3_acc_all",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS_ALL})",
        "dr4_acc_all",
    )

    vizier(
        IDIA + "?-source=B/vsx/vsx&Name=DV%20Gru&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=5",
        "vsx_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&Name=V707%20And&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=5",
        "vsx_v707.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=333.16158-54.29125&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_dvgru_cone.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=125.65938-33.03830&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_552_cone.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=301.60364+28.53904&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_244_cone.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=357.09830+36.31113&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_v707_cone.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=356.84398+39.29933&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_455_cone.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&-c=134.58082-43.87467&-c.rs=60&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=8",
        "vsx_307_cone.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=333.16158-54.29125&-c.rs=30&-out.max=5",
        "asassn_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=125.65938-33.03830&-c.rs=30&-out.max=5",
        "asassn_552.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=301.60364+28.53904&-c.rs=30&-out.max=5",
        "asassn_244.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=357.09830+36.31113&-c.rs=30&-out.max=5",
        "asassn_v707.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=356.84398+39.29933&-c.rs=30&-out.max=5",
        "asassn_455.tsv",
    )
    vizier(
        IDIA + "?-source=II/366/catv2021&-c=134.58082-43.87467&-c.rs=30&-out.max=5",
        "asassn_307.tsv",
    )
    vizier(
        IDIA + "?-source=B/gcvs/gcvs_cat&GCVS=DV%20Gru&-out.max=3",
        "gcvs_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=B/gcvs/gcvs_cat&GCVS=V0707%20And&-out.max=3",
        "gcvs_v707.tsv",
    )
    vizier(
        IDIA + "?-source=I/239/hip_main&HIP=109642&-out=HIP,HD,Vmag,Plx,B-V&-out.max=3",
        "hip_109642.tsv",
    )
    vizier(
        IDIA + "?-source=III/135A/catalog&HD=210572&-out=HD,DM,SpType,HIP&-out.max=3",
        "hd_210572.tsv",
    )
    vizier(
        IDIA + "?-source=B/wds/wds&-c=333.16158-54.29125&-c.rs=20&-out.max=5",
        "wds_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=B/wds/wds&-c=356.84398+39.29933&-c.rs=20&-out.max=5",
        "wds_455.tsv",
    )
    vizier(
        IDIA + "?-source=II/335/galex_ais&-c=333.16158-54.29125&-c.rs=20&-out.max=5",
        "galex_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=II/335/galex_ais&-c=356.84398+39.29933&-c.rs=20&-out.max=5",
        "galex_455.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=6509024934249557376&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=5546912746259067264&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_552.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=2029046561868052992&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_244.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=2879521967035566208&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_v707.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=1920862417342740096&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_455.tsv",
    )
    vizier(
        IDIA + "?-source=J/A+A/670/A75&GaiaDR3=5331803947790932224&-out=Name,GaiaDR3,binPer,Per&-out.max=3",
        "cza_307.tsv",
    )

    fetch("https://zenodo.org/api/records/25408167", CACHE / "zenodo" / "islam_25408167.json")
    fetch("https://zenodo.org/api/records/25340387", CACHE / "zenodo" / "islam_25340387.json")
    fetch(
        "https://arxiv.org/api/query?search_query=all:%22DV+Gru%22&start=0&max_results=5",
        CACHE / "arxiv" / "all_DV_Gru_retry.xml",
    )
    time.sleep(3.2)
    fetch(
        "https://arxiv.org/api/query?search_query=all:%22V707+And%22&start=0&max_results=5",
        CACHE / "arxiv" / "all_V707_And_retry.xml",
    )
    time.sleep(3.2)
    fetch(
        "https://arxiv.org/api/query?search_query=all:265613590&start=0&max_results=5",
        CACHE / "arxiv" / "all_265613590_retry.xml",
    )
    time.sleep(3.2)
    fetch("https://arxiv.org/html/2211.05283", CACHE / "pages" / "arxiv_chen.html")
    fetch("https://arxiv.org/html/1907.11927", CACHE / "pages" / "arxiv_mellon.html")
    fetch(
        "https://www.mdpi.com/2075-4434/10/5/97/htm",
        CACHE / "pages" / "mkrtichian_2022.html",
    )
    fetch(
        "http://www.konkoly.hu/cgi-bin/IBVS?5674",
        CACHE / "pages" / "ibvs5674.html",
    )


if __name__ == "__main__":
    main()
