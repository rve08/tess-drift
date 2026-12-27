"""Follow-up lookups for 13-novelty-new-claims. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "mast", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}

STARS = [
    ("238878215", "4643798187526053632", "40.214707812880697", "-73.436918947087804", "TYC 9151-00434-1", "2MASS J02405127-7326138"),
    ("125787704", "5612234697703939200", "115.159659530688", "-27.3195703178454", "", "2MASS J07403832-2719104"),
    ("412074304", "6060833930032002176", "189.91941043803001", "-57.915278259798498", "TYC 8654-00019-1", "2MASS J12394066-5754549"),
    ("59453672", "3363552132614602880", "108.569905732565", "+20.2731567223437", "TYC 1354-00371-1", "2MASS J07141678+2016232"),
    ("370440624", "5243829651635260544", "143.23196541090101", "-68.681089045113794", "", "2MASS J09325569-6840520"),
    ("414026507", "2007566227834657280", "336.83768795238302", "+56.740349275887297", "TYC 3991-00580-1", "2MASS J22272105+5644253"),
    ("470026602", "2197919453268607744", "331.07143566631697", "+55.435327564064998", "", "2MASS J22041714+5526070"),
    ("306768262", "2935991578576614912", "107.88177209767299", "-15.561463298766", "", "2MASS J07113162-1533412"),
    ("11479549", "2060834645625452288", "303.93789984008498", "+37.598636182395097", "", "2MASS J20154510+3735551"),
    ("195335089", "1872913471188045184", "313.72705157935701", "+39.848685469596901", "", "2MASS J20545449+3950553"),
]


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


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
            headers = {k.lower(): v for k, v in resp.headers.items()}
        print("GET", dest.name, dest.stat().st_size, headers.get("last-modified", ""))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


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


def main() -> None:
    ids = [s[1] for s in STARS]
    for i in range(0, len(ids), 3):
        chunk = ",".join(ids[i : i + 3])
        tag = f"dr3_src_{i//3}"
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, "
            "non_single_star, radial_velocity, teff_gspphot "
            f"FROM gaiadr3.gaia_source WHERE source_id IN ({chunk})",
            tag,
        )
        tap(
            "SELECT source_id, nss_solution_type, period, period_error, eccentricity, "
            "semi_amplitude_primary, goodness_of_fit, significance "
            f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({chunk})",
            f"dr3_nss_{i//3}",
        )

    # Gaia DR4 NSS: try both naming conventions used earlier.
    for i in range(0, len(ids), 3):
        chunk = ",".join(ids[i : i + 3])
        tap(
            "SELECT source_id, solution_type, period, period_error, eccentricity "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({chunk})",
            f"dr4_nss_{i//3}",
        )

    for tic, gaia, ra, dec, tyc, twomass in STARS:
        ads(f'identifier:"Gaia DR3 {gaia}" OR abs:"{gaia}" OR full:"{gaia}"', f"gaia_{tic}")
        ads(f'full:"{twomass}" OR identifier:"{twomass}"', f"2mass_{tic}")
        if tyc:
            ads(f'full:"{tyc}" OR identifier:"{tyc}"', f"tyc_{tic}")
        fetch(
            "http://export.arxiv.org/api/query?"
            + urllib.parse.urlencode(
                {"search_query": f'all:"TIC {tic}"', "max_results": 8}
            ),
            CACHE / "arxiv" / f"quoted_tic{tic}.xml",
            timeout=45,
        )
        fetch(
            "https://vizier.idia.ac.za/viz-bin/votable?-source=B/vsx/vsx&-c="
            + urllib.parse.quote(f"{ra} {dec}")
            + "&-c.rs=30",
            CACHE / "vsx" / f"tic{tic}.xml",
            timeout=45,
        )
        fetch(
            f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=0.5&vmag_min=&vmag_max=&amplitude_min=&amplitude_max=&period_min=&period_max=&lksl_min=&lksl_max=&class_prob_min=&class_prob_max=&parallax_min=&parallax_max=&name=",
            CACHE / "pages" / f"asassn_{tic}.html",
            timeout=45,
        )
        time.sleep(0.3)

    ads('abs:"QLP" AND (abs:"timestamp" OR abs:"barycentric" OR abs:"ephemeris")', "qlp_time_abs")
    ads('full:"QLP" AND full:"timestamp" AND full:"TESS"', "qlp_time_full")
    ads('full:"Quick Look Pipeline" AND full:"timestamp"', "qlp_pipe_time")
    ads('title:"QLP Data Release Notes"', "qlp_drn")
    ads('abs:"QLP" AND abs:"Sector 14" AND abs:"TESS"', "qlp_s14b")
    ads('full:"QLP" AND full:"Sector 15" AND full:"timestamp"', "qlp_s15_time")
    ads('full:"QLP" AND full:"Sector 80"', "qlp_s80")
    ads('full:"QLP" AND full:"Sector 85"', "qlp_s85")
    ads('full:"barycentric" AND full:"QLP" AND full:"TESS"', "qlp_bary")

    fetch(
        "https://archive.stsci.edu/hlsps/qlp/hlsp_qlp_tess_ffi_all_tess_v1_readme.txt",
        CACHE / "mast" / "qlp_readme.txt",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/hlsps/qlp/hlsp_qlp_tess_ffi_all_tess_v1_data-prod-desc.pdf",
        CACHE / "mast" / "qlp_datadesc.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/",
        CACHE / "mast" / "drn_dir.html",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/tess/tess_drn.html",
        CACHE / "mast" / "tess_drn.html",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_14_drn17_v03.pdf",
        CACHE / "mast" / "drn_s14_v03.pdf",
        timeout=45,
    )
    fetch(
        "https://heasarc.gsfc.nasa.gov/docs/tess/data-release-notes.html",
        CACHE / "mast" / "heasarc_drn.html",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/missions-and-data/tess",
        CACHE / "mast" / "tess_home.html",
        timeout=45,
    )
    fetch(
        "https://outerspace.stsci.edu/display/TESS/TESS+Archive+Manual",
        CACHE / "mast" / "archive_manual2.html",
        timeout=45,
    )
    fetch(
        "https://github.com/mitqcr/qlp",
        CACHE / "pages" / "github_qlp.html",
        timeout=45,
    )
    fetch(
        "https://github.com/lightkurve/lightkurve/issues?q=QLP+timestamp",
        CACHE / "pages" / "lightkurve_qlp.html",
        timeout=45,
    )

    # Kostov quadruple papers
    fetch("https://arxiv.org/html/2202.05790", CACHE / "pages" / "kostov2022.html", timeout=90)
    fetch("https://arxiv.org/html/2308.10356", CACHE / "pages" / "kostov2024.html", timeout=90)
    fetch("https://arxiv.org/abs/2202.05790", CACHE / "pages" / "kostov2022_abs.html", timeout=45)
    fetch("https://arxiv.org/abs/2308.10356", CACHE / "pages" / "kostov2024_abs.html", timeout=45)

    # Villanova EB catalog pages
    for tic, *_ in STARS:
        fetch(
            f"http://keplerEBs.villanova.edu/overview/?k={tic}",
            CACHE / "pages" / f"villanova_{tic}.html",
            timeout=30,
        )


if __name__ == "__main__":
    main()
