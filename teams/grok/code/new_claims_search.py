"""ADS/arXiv/Gaia/ExoFOP/VSX/MAST lookups for 13-novelty-new-claims. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "mast"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = (
    "238878215",
    "125787704",
    "412074304",
    "59453672",
    "370440624",
    "414026507",
    "470026602",
    "306768262",
    "11479549",
    "195335089",
)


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
    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
            timeout=45,
        )
        time.sleep(0.2)
        ads(f'title:"TIC {tic}" OR abs:"TIC {tic}" OR identifier:"TIC {tic}"', f"tic_{tic}")
        ads(f'full:"TIC {tic}"', f"full_tic_{tic}")
        fetch(
            "http://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": f"all:TIC {tic}", "max_results": 8}),
            CACHE / "arxiv" / f"tic{tic}.xml",
            timeout=45,
        )
        time.sleep(0.4)

    ads('abs:"QLP" AND abs:"TESS" AND (abs:"timestamp" OR abs:"barycentric" OR abs:"clock")', "qlp_clock")
    ads('title:"QLP" AND abs:"TESS"', "qlp_title")
    ads('abs:"Quick Look Pipeline" AND abs:"TESS"', "qlp_pipeline")
    ads('abs:"QLP" AND abs:"sector 14"', "qlp_s14")
    ads('full:"QLP" AND full:"wrong time"', "qlp_wrong")

    fetch(
        "https://archive.stsci.edu/hlsp/qlp",
        CACHE / "mast" / "qlp_hlsp.html",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions-and-data/tess/data-products",
        CACHE / "mast" / "tess_data_products.html",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_14_drn17_v02.pdf",
        CACHE / "mast" / "drn_s14.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_15_drn18_v02.pdf",
        CACHE / "mast" / "drn_s15.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_80_drn113_v01.pdf",
        CACHE / "mast" / "drn_s80.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_85_drn118_v01.pdf",
        CACHE / "mast" / "drn_s85.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_100_drn133_v01.pdf",
        CACHE / "mast" / "drn_s100.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_101_drn134_v01.pdf",
        CACHE / "mast" / "drn_s101.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_102_drn135_v01.pdf",
        CACHE / "mast" / "drn_s102.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_103_drn136_v01.pdf",
        CACHE / "mast" / "drn_s103.pdf",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_104_drn137_v01.pdf",
        CACHE / "mast" / "drn_s104.pdf",
        timeout=60,
    )
    fetch(
        "https://heasarc.gsfc.nasa.gov/docs/tess/data-release-notes.html",
        CACHE / "mast" / "drn_index.html",
        timeout=60,
    )
    fetch(
        "https://outerspace.stsci.edu/display/TESS/TESS+Archive+Manual",
        CACHE / "mast" / "tess_archive_manual.html",
        timeout=60,
    )
    fetch(
        "https://archive.stsci.edu/hlsp/qlp/qlp_hlsp_readme.txt",
        CACHE / "mast" / "qlp_readme.txt",
        timeout=45,
    )
    fetch(
        "https://archive.stsci.edu/hlsps/qlp/documents/hlsp_qlp_tess_ffi_all_tess_v01_readme.txt",
        CACHE / "mast" / "qlp_readme2.txt",
        timeout=45,
    )

if __name__ == "__main__":
    main()
