"""Remaining catalogue/ADS/Gaia/Zenodo queries for 6-dark-stars-novelty. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark"
for sub in ("ads", "arxiv", "gaia", "pages", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDIA = "https://vizier.idia.ac.za/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            code = resp.status
        dest.write_bytes(body)
        print("GET", dest.name, code, len(body))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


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
    time.sleep(0.4)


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
            print("TAP", name, body[:240].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, str(exc)[:120])
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )


def main() -> None:
    viz = [
        (
            "vsx_129.tsv",
            IDIA
            + "?-source=B/vsx/vsx&-c=118.776-28.988&-c.rs=90&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=10",
        ),
        (
            "kepler_kirk.tsv",
            IDIA + "?-source=J/AJ/151/68/table1&KIC=6936699&-out=KIC,Period,Morph&-out.max=3",
        ),
        (
            "kepler_kirk2.tsv",
            IDIA + "?-source=J/AJ/151/68&KIC=6936699&-out.max=3",
        ),
        (
            "galex_158.tsv",
            IDIA
            + "?-source=II/335/galex_ais&-c=287.828+42.457&-c.rs=20&-out=objid,FUVmag,NUVmag,RAJ2000,DEJ2000&-out.max=5",
        ),
        (
            "galex_129.tsv",
            IDIA
            + "?-source=II/335/galex_ais&-c=118.776-28.988&-c.rs=20&-out=objid,FUVmag,NUVmag,RAJ2000,DEJ2000&-out.max=5",
        ),
        (
            "galex312_158.tsv",
            IDIA
            + "?-source=II/312/ais&-c=287.828+42.457&-c.rs=20&-out=Name,FUVmag,NUVmag&-out.max=5",
        ),
        (
            "allwise_158.tsv",
            IDIA
            + "?-source=II/328/allwise&-c=287.828+42.457&-c.rs=10&-out=AllWISE,W1mag,W2mag,W3mag&-out.max=3",
        ),
        (
            "allwise_129.tsv",
            IDIA
            + "?-source=II/328/allwise&-c=118.776-28.988&-c.rs=10&-out=AllWISE,W1mag,W2mag,W3mag&-out.max=3",
        ),
        (
            "xmm_158.tsv",
            IDIA + "?-source=IX/69/xmm4d13s&-c=287.828+42.457&-c.rs=30&-out.max=3",
        ),
        (
            "xmm_129.tsv",
            IDIA + "?-source=IX/69/xmm4d13s&-c=118.776-28.988&-c.rs=30&-out.max=3",
        ),
        (
            "kic_158.tsv",
            IDIA + "?-source=V/133/kic&KIC=6936699&-out=KIC,Teff,logg,Rad,kepmag&-out.max=3",
        ),
        (
            "asassn_129.tsv",
            IDIA
            + "?-source=II/366/catalog&-c=118.776-28.988&-c.rs=30&-out=ASASSN-V,Type,Period&-out.max=5",
        ),
    ]
    for name, url in viz:
        fetch(url, CACHE / "pages" / name, timeout=70)
        time.sleep(0.6)

    ads('full:"ASASSN-V J075506.24-285915.8"', "full_asassn129")
    ads('full:"TIC 158631654"', "full_tic158_space")
    ads('full:"TIC 129269311"', "full_tic129_space")
    ads("title:\"HP Dra\" white dwarf", "hp_dra_wd")
    ads("title:\"CY Ari\" white dwarf", "cy_ari_wd")
    ads("identifier:2021RNAAS...5..170J", "id_hp_dra")
    ads("identifier:2022RNAAS...6..142B", "id_ar_lac")

    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, "
        "a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, "
        "semi_amplitude_primary, inclination "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr4_nss_detail",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity, "
        "a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes "
        "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr3_nss_detail",
    )
    tap(
        "SELECT source_id, parallax, parallax_error, phot_g_mean_mag, ruwe "
        "FROM gaiadr3.gaia_source WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr3_plx",
    )
    tap(
        "SELECT source_id, parallax, parallax_error, phot_g_mean_mag "
        "FROM gaiadr4.gaia_source WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr4_plx",
    )

    fetch(
        "https://zenodo.org/api/records?q=158631654&size=5",
        CACHE / "zenodo" / "q158.json",
    )
    fetch(
        "https://zenodo.org/api/records?q=129269311&size=5",
        CACHE / "zenodo" / "q129.json",
    )
    fetch(
        "https://zenodo.org/api/records?q=2102510053312028928&size=5",
        CACHE / "zenodo" / "qgaia158.json",
    )
    fetch(
        "https://zenodo.org/api/records/25047082",
        CACHE / "zenodo" / "doos.json",
    )
    fetch(
        "https://zenodo.org/api/records/24817706",
        CACHE / "zenodo" / "taubenheim.json",
    )
    fetch(
        "https://export.arxiv.org/api/query?search_query=ti:%22HP+Dra%22&max_results=5",
        CACHE / "arxiv" / "hp_dra.xml",
    )
    fetch(
        "https://www.aanda.org/articles/aa/pdf/2009/33/aa11514-08.pdf",
        CACHE / "pages" / "huelamo2009.pdf",
    )
    fetch(
        "https://arxiv.org/pdf/2106.05011",
        CACHE / "pages" / "arxiv_2106.05011.pdf",
    )
    fetch(
        "https://github.com/search?q=158631654&type=repositories",
        CACHE / "pages" / "github_158b.html",
    )
    fetch(
        "https://github.com/search?q=129269311&type=repositories",
        CACHE / "pages" / "github_129b.html",
    )


if __name__ == "__main__":
    main()
