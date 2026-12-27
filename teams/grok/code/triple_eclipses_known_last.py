"""Last lookups for 59-grok-a: VizieR CFA, VSX HTML, ADS names, GitHub, Zenodo."""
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
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
HOST = "vizier.cfa.harvard.edu"

NAMES = {
    "421256472": ["TIC 421256472", "2MASS J14272201-8229553"],
    "270848701": ["TIC 270848701", "GDS_J0848242-472308", "ASASSN-V J084824.33-472309.0"],
    "353151196": ["DM Sge", "TYC 1603-363-1", "TIC 353151196"],
    "322159738": ["TIC 322159738", "2MASS J05453137+5859219"],
    "170740143": ["KIC 5039441", "KOI-6125", "TIC 170740143"],
    "320829443": ["NSVS 8133638", "TIC 320829443"],
    "57403673": ["ASAS J112807-3454.8", "TIC 57403673"],
    "141875983": ["NSVS 2729390", "TYC 3851-946-1", "TIC 141875983"],
}


def fetch(url: str, dest: Path, timeout: int = 35) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_bytes()[:40]
        text = dest.read_text(encoding="utf-8", errors="replace")[:300]
        if not head.startswith((b"HTTPError", b"URLError", b"Timeout", b"OSError")) and "Error=The database" not in text:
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


def ads(q: str, name: str, rows: int = 12) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40:
        rec = json.loads(dest.read_text(encoding="utf-8"))
        if not rec.get("error"):
            print("ADS", name, "skip", rec.get("numFound"), flush=True)
            return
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
    time.sleep(0.3)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)


def main() -> None:
    print("start last", flush=True)
    ads('full:"DM Sge"', "full_dm_sge_only", rows=20)
    ads('full:"KIC 5039441"', "full_kic5039441", rows=15)
    ads('full:"KOI-6125"', "full_koi6125", rows=10)
    ads('full:"NSVS 8133638"', "full_nsvs8133638", rows=10)
    ads('full:"NSVS 2729390"', "full_nsvs2729390", rows=10)
    ads('full:"ASAS J112807-3454.8"', "full_asas112807", rows=10)
    ads('full:"TYC 1603-363-1" OR full:"TYC 1603-00363-1"', "full_tyc1603", rows=10)
    ads('full:"TYC 3851-946-1" OR full:"TYC 3851-00946-1"', "full_tyc3851", rows=10)
    ads('full:"GDS_J0848242-472308"', "full_gds0848", rows=10)
    ads('full:"Canli" AND full:"421256472"', "canli_421", rows=5)
    fetch(
        "https://github.com/arhancanli/quantavane-astronomy-records",
        CACHE / "pages" / "github_canli.html",
        timeout=30,
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=search.top&search=DM+Sge",
        CACHE / "vsx" / "html_dm_sge.html",
        timeout=30,
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=search.top&search=KIC+5039441",
        CACHE / "vsx" / "html_kic5039441.html",
        timeout=30,
    )
    for s in STARS:
        tic = s["tic"]
        ra = s.get("ra") or ""
        dec = s.get("dec") or ""
        gaia = s.get("gaia_dr3") or ""
        fetch(
            f"https://www.aavso.org/vsx/index.php?view=search.top&search=TIC+{tic}",
            CACHE / "vsx" / f"html_tic_{tic}.html",
            timeout=25,
        )
        if ra and dec:
            cone = f"-c={ra}%20{dec}&-c.rs=20"
            vizier("B/vsx/vsx", cone, f"cfa2_vsx_{tic}")
            vizier("II/366/catv2021", cone, f"cfa2_asassn_{tic}")
            vizier("B/gcvs/gcvs_cat", cone, f"cfa2_gcvs_{tic}")
            vizier("B/wds/wds", cone, f"cfa2_wds_{tic}")
            vizier("B/sb9/main", cone, f"cfa2_sb9_{tic}")
            vizier("II/246/out", cone, f"cfa2_twomass_{tic}")
            vizier("J/ApJS/249/18/table2", cone, f"cfa2_ztf_{tic}")
            vizier("J/A+A/670/A75", cone, f"cfa2_czav_{tic}")
            vizier("I/355/gaiadr3", f"Source={gaia}", f"cfa2_gaia_dr3_{tic}")
            vizier("J/ApJS/258/16", f"TIC={tic}", f"cfa2_prsa_{tic}")
        for ident in NAMES[tic]:
            ads(f'full:"{ident}"', f"last_{tic}_{ident.replace(' ', '_').replace('/', '_')}", rows=10)
        fetch(
            "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": f'"{tic}"', "size": 8}),
            CACHE / "zenodo" / f"quoted_{tic}.json",
            timeout=35,
        )
        fetch(
            "https://github.com/search?q=" + urllib.parse.quote(tic) + "&type=repositories",
            CACHE / "pages" / f"github_repo_{tic}.html",
            timeout=25,
        )
    fetch(
        "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": '"DM Sge"', "size": 8}),
        CACHE / "zenodo" / "quoted_dm_sge.json",
        timeout=35,
    )
    fetch(
        "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": '"KIC 5039441"', "size": 8}),
        CACHE / "zenodo" / "quoted_kic5039441.json",
        timeout=35,
    )
    print("done last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
