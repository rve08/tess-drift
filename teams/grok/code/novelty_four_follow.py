"""Follow-up lookups for 19-grok-a-novelty-four. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_four"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "vsx", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
FIVE = [
    ("125787704", "5612234697703939200"),
    ("412074304", "6060833930032002176"),
    ("59453672", "3363552132614602880"),
    ("370440624", "5243829651635260544"),
    ("414026507", "2007566227834657280"),
]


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
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 120) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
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
    fetch(
        "https://zenodo.org/api/records/25590811/files/74_star_pairs_changing_eclipses.zip/content",
        CACHE / "zenodo" / "74_star_pairs_changing_eclipses.zip",
        timeout=180,
    )
    zpath = CACHE / "zenodo" / "74_star_pairs_changing_eclipses.zip"
    if zpath.exists() and zpath.stat().st_size > 1000 and zipfile.is_zipfile(zpath):
        out = CACHE / "zenodo" / "unzipped"
        out.mkdir(exist_ok=True)
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(out)
            print("UNZIP", len(zf.namelist()))
            for name in zf.namelist():
                print("ZIPFILE", name)

    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        "WHERE source_id IN (452517621170612352,1855731952724491520)",
        "dr3_nss_retry",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        "WHERE source_id IN (452517621170612352,1855731952724491520)",
        "dr4_src",
    )
    ids5 = ",".join(g for _, g in FIVE)
    tap(
        "SELECT source_id, ra, dec FROM gaiadr3.gaia_source WHERE source_id IN ("
        + ",".join(g for _, g in FIVE[:3])
        + ")",
        "dr3_five_a",
    )
    tap(
        "SELECT source_id, ra, dec FROM gaiadr3.gaia_source WHERE source_id IN ("
        + ",".join(g for _, g in FIVE[3:])
        + ")",
        "dr3_five_b",
    )

    ads('full:"HIP 102037" OR abs:"HIP 102037"', "hip102037")
    ads('full:"HIP102037"', "hip102037b")
    ads('full:"TYC 2174-261-1" OR full:"TYC 2174-00261-1"', "tyc2174")
    ads('full:"TYC 3687-1661-1" OR full:"TYC 3687-01661-1"', "tyc3687")
    ads('full:"HD 102037"', "hd102037")
    ads('full:"2MASS J20404227+2604451" OR full:"20404227+2604451"', "mass_291")
    ads('full:"2MASS J02334804+5332079" OR full:"02334804+5332079"', "mass_249")
    ads('full:"mutual inclination" AND full:"eclipsing" AND full:"Gaia"', "mutual_gaia")
    ads(
        'full:"Gaia" AND (full:"along-scan" OR full:"epoch astrometry") AND full:"eclipsing binary" AND (full:orientation OR full:"position angle" OR full:node)',
        "method_orient",
    )
    ads('title:"epoch astrometry" AND abs:eclipsing AND abs:Gaia', "method_title")
    ads('full:"photocenter motion" AND full:TESS AND full:eclipsing AND full:Gaia', "photo_tess")

    fetch(
        "https://vizier.idia.ac.za/viz-bin/votable?-source=B/vsx/vsx&-c=38.4502%2B53.5356&-c.rs=30",
        CACHE / "vsx" / "tic249892331.xml",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/votable?-source=B/vsx/vsx&-c=310.1763%2B26.0791&-c.rs=30",
        CACHE / "vsx" / "tic291145873.xml",
    )
    fetch(
        "https://asas-sn.osu.edu/variables?ra=38.4502&dec=53.5356&radius=0.5",
        CACHE / "pages" / "asassn_249892331.html",
    )
    fetch(
        "https://asas-sn.osu.edu/variables?ra=310.1763&dec=26.0791&radius=0.5",
        CACHE / "pages" / "asassn_291145873.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=102037&-out=HIP,HD,Vmag,SpType,Plx&-out.max=3",
        CACHE / "vizier" / "hip_102037.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/wds/wds&-c=310.1763%2B26.0791&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "wds_291.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/wds/wds&-c=38.4502%2B53.5356&-c.rs=30&-out.max=10",
        CACHE / "vizier" / "wds_249.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&-c=310.1763%2B26.0791&-c.rs=60&-out.max=10",
        CACHE / "vizier" / "sb9_291.tsv",
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=HIP+102037&output.format=ASCII",
        CACHE / "pages" / "simbad_hip102037.txt",
    )
    fetch(
        "https://simbad.u-strasbg.fr/simbad/sim-id?Ident=HIP+102037",
        CACHE / "pages" / "simbad_hip102037.html",
    )
    fetch(
        "http://export.arxiv.org/api/query?search_query=all:%22HIP+102037%22&start=0&max_results=8",
        CACHE / "arxiv" / "hip102037.xml",
    )
    fetch(
        "http://export.arxiv.org/api/query?search_query=all:%22249892331%22&start=0&max_results=5",
        CACHE / "arxiv" / "tic249.xml",
    )
    fetch(
        "http://export.arxiv.org/api/query?search_query=all:%22291145873%22&start=0&max_results=5",
        CACHE / "arxiv" / "tic291.xml",
    )


if __name__ == "__main__":
    main()
