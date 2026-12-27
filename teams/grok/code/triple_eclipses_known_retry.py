"""Retry failed catalogues and remaining names for 59-grok-a."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triple_eclipses_known"
UA = {"User-Agent": "tess-drift-grok/1.0 (research)"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
HOSTS = ["vizier.cds.unistra.fr", "vizier.cfa.harvard.edu"]

NAMES = {
    "421256472": [
        "TIC 421256472",
        "Gaia DR3 5772491919057111424",
        "2MASS J14272201-8229553",
        "UCAC4 038-010088",
    ],
    "270848701": [
        "TIC 270848701",
        "Gaia DR3 5329503318496519680",
        "2MASS J08482429-4723083",
        "ASASSN-V J084824.33-472309.0",
        "GDS_J0848242-472308",
    ],
    "353151196": [
        "TIC 353151196",
        "Gaia DR3 4515264384911734016",
        "2MASS J19150589+1825521",
        "TYC 1603-00363-1",
        "DM Sge",
        "ASASSN-V J191505.91+182550.0",
    ],
    "322159738": [
        "TIC 322159738",
        "Gaia DR3 270031882460719360",
        "2MASS J05453137+5859219",
    ],
    "170740143": [
        "TIC 170740143",
        "Gaia DR3 2073575717651114752",
        "2MASS J19533836+4009244",
        "KIC 5039441",
        "KOI-6125",
        "ASASSN-V J195338.36+400924.3",
    ],
    "320829443": [
        "TIC 320829443",
        "Gaia DR3 4583434208889857152",
        "2MASS J18065754+2741277",
        "NSVS 8133638",
        "ASASSN-V J180657.68+274127.4",
    ],
    "57403673": [
        "TIC 57403673",
        "Gaia DR3 5399303172779467776",
        "2MASS J11280679-3454488",
        "ASAS J112807-3454.8",
        "ASASSN-V J112806.68-345448.7",
    ],
    "141875983": [
        "TIC 141875983",
        "Gaia DR3 1561491847871239680",
        "2MASS J13530699+5436299",
        "TYC 3851-00946-1",
        "NSVS 2729390",
        "ASASSN-V J135307.04+543630.0",
    ],
}

PAPERS = [
    "2205.03934",
    "2101.03433",
    "2309.14200",
    "2609.25332",
    "2608.13034",
]


def fetch(url: str, dest: Path, timeout: int = 40, headers: dict | None = None) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=headers or UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def vizier(source: str, extra: str, name: str) -> None:
    dest = CACHE / "vizier" / f"cds2_{name}.tsv"
    for host in HOSTS:
        url = f"https://{host}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
        if fetch(url, dest, timeout=35):
            text = dest.read_text(encoding="utf-8", errors="replace")
            if "database is not currently reachable" in text or "Error=The database" in text:
                print("VIZIER unreachable", host, name, flush=True)
                continue
            return
        time.sleep(0.2)


def ads(q: str, name: str, rows: int = 12) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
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
    time.sleep(0.25)


def gaia_acc() -> None:
    ids = ",".join(s["gaia_dr3"] for s in STARS[:3])
    q = (
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})"
    )
    url = "https://gea.esac.esa.int/tap-server/tap/sync"
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}
    ).encode()
    dest = CACHE / "gaia" / "dr3_acc_retry_0.json"
    try:
        req = urllib.request.Request(url, data=data, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print("GAIA acc retry", dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GAIA acc retry FAIL", type(exc).__name__, flush=True)


def main() -> None:
    print("start retry", flush=True)
    gaia_acc()
    for arx in PAPERS:
        fetch(f"https://arxiv.org/html/{arx}", CACHE / "arxiv" / f"{arx}.html", timeout=40)
        fetch(f"https://arxiv.org/pdf/{arx}.pdf", CACHE / "arxiv" / f"{arx}.pdf", timeout=50)
        fetch(f"https://arxiv.org/abs/{arx}", CACHE / "arxiv" / f"{arx}_abs.html", timeout=30)
    fetch(
        "https://github.com/arhancanli/quantavane-astronomy-records",
        CACHE / "pages" / "github_canli.html",
        timeout=30,
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=DM+Sge&output.format=ASCII",
        CACHE / "simbad" / "ascii_dm_sge.txt",
        timeout=30,
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=api.object&ident=DM+Sge&format=json",
        CACHE / "vsx" / "api_dm_sge.json",
        timeout=30,
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=search.top&search=DM+Sge",
        CACHE / "vsx" / "html_dm_sge.html",
        timeout=30,
    )
    vizier("B/gcvs/gcvs_cat", "GCVS=DM%20Sge", "gcvs_dm_sge")
    vizier("B/vsx/vsx", "Name=DM%20Sge", "vsx_dm_sge")
    ads('full:"DM Sge"', "retry_full_dm_sge", rows=15)
    ads('full:"KIC 5039441"', "retry_full_kic5039441", rows=15)
    ads('full:"KOI-6125"', "retry_full_koi6125", rows=10)
    ads('full:"NSVS 8133638"', "retry_full_nsvs8133638", rows=10)
    ads('full:"NSVS 2729390"', "retry_full_nsvs2729390", rows=10)
    ads('full:"ASAS J112807-3454.8"', "retry_full_asas112807", rows=10)
    ads('full:"TYC 1603-363-1" OR full:"TYC 1603-00363-1"', "retry_full_tyc1603", rows=10)
    ads('full:"TYC 3851-946-1" OR full:"TYC 3851-00946-1"', "retry_full_tyc3851", rows=10)
    ads('full:"GDS_J0848242-472308"', "retry_full_gds0848", rows=10)
    ads(
        'year:2020-2026 AND (abs:"triply eclipsing" OR abs:"third-body eclipse") AND (abs:"W UMa" OR abs:overcontact OR abs:contact)',
        "retry_wuma_te",
        rows=15,
    )
    for s in STARS:
        tic = s["tic"]
        ra = s["ra"]
        dec = s["dec"]
        gaia = s["gaia_dr3"]
        cone = f"-c={ra}%20{dec}&-c.rs=15"
        vizier("IV/38/tic", f"TIC={tic}", f"tic_{tic}")
        vizier("B/vsx/vsx", cone, f"vsx_{tic}")
        vizier("II/366/catv2021", cone, f"asassn_{tic}")
        vizier("B/gcvs/gcvs_cat", cone, f"gcvs_{tic}")
        vizier("B/wds/wds", cone, f"wds_{tic}")
        vizier("B/sb9/main", cone, f"sb9_{tic}")
        vizier("II/246/out", cone, f"twomass_{tic}")
        vizier("J/ApJS/249/18/table2", cone, f"ztf_{tic}")
        vizier("J/A+A/670/A75", cone, f"czav_{tic}")
        vizier("J/AJ/171/29/table2", f"TIC={tic}", f"k2026_{tic}")
        vizier("J/ApJS/258/16/table2", f"TIC={tic}", f"prsa_{tic}")
        vizier("I/355/gaiadr3", f"Source={gaia}", f"gaia_dr3_{tic}")
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-id?Ident="
            + urllib.parse.quote(f"TIC {tic}")
            + "&output.format=ASCII",
            CACHE / "simbad" / f"ascii_tic_{tic}.txt",
            timeout=30,
        )
        fetch(
            "https://www.aavso.org/vsx/index.php?view=api.object&ident="
            + urllib.parse.quote(f"TIC {tic}")
            + "&format=json",
            CACHE / "vsx" / f"api_tic_{tic}.json",
            timeout=25,
        )
        fetch(
            "https://zenodo.org/api/records?"
            + urllib.parse.urlencode({"q": f'"{tic}"', "size": 8}),
            CACHE / "zenodo" / f"quoted_{tic}.json",
            timeout=35,
        )
        fetch(
            "https://github.com/search?q=" + urllib.parse.quote(tic) + "&type=code",
            CACHE / "pages" / f"github_code_{tic}.html",
            timeout=25,
        )
        for ident in NAMES[tic]:
            slug = ident.replace(" ", "_").replace("/", "_").replace("+", "p")
            ads(f'full:"{ident}"', f"retry_{tic}_{slug}", rows=8)
            fetch(
                "https://simbad.cds.unistra.fr/simbad/sim-id?Ident="
                + urllib.parse.quote(ident)
                + "&output.format=ASCII",
                CACHE / "simbad" / f"ascii_{tic}_{slug}.txt",
                timeout=25,
            )
            fetch(
                "https://export.arxiv.org/api/query?"
                + urllib.parse.urlencode({"search_query": f'all:"{ident}"', "max_results": 8}),
                CACHE / "arxiv" / f"name_{tic}_{slug}.xml",
                timeout=30,
            )
    print("done retry", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
