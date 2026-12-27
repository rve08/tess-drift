"""Finish remaining 5-clocks-novelty queries. ADS_TOKEN is never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "clocks"
ADS_DIR = CACHE / "ads3"
GAIA_DIR = CACHE / "gaia"
SIMBAD_DIR = CACHE / "simbad3"
for d in (ADS_DIR, GAIA_DIR, SIMBAD_DIR):
    d.mkdir(parents=True, exist_ok=True)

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
    (ADS_DIR / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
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
            (GAIA_DIR / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, body[:180].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(3 + attempt * 2)
    (GAIA_DIR / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print("TAP", name, "FAIL", last)


def fetch(url: str, dest: Path) -> None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok/1.0"})
        with urllib.request.urlopen(req, timeout=40) as resp:
            body = resp.read()
            code = resp.status
        dest.write_bytes(body)
        print("GET", dest.name, code, len(body))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:120])


def main() -> None:
    ads_queries = [
        ('full:"255921197"', "full_255921197"),
        ('full:"202490797"', "full_202490797"),
        ('full:"377278259"', "full_377278259"),
        ('full:"55746262"', "full_55746262"),
        ('full:"4761540214820969216"', "full_gaia476"),
        ('full:"BD+70 1123"', "full_bd70"),
        ('full:"BD+70°1123"', "full_bd70deg"),
        ('full:"HD 136709"', "full_hd136709"),
        ('full:"HIP 74943"', "full_hip74943"),
        ('full:"KELT KC21C00851"', "full_kelt"),
        ('abs:"HD 136709"', "abs_hd136709"),
        ('abs:"BD+70 1123"', "abs_bd70"),
        ('identifier:"HD 136709"', "id_hd136709"),
        ('identifier:"HIP 74943"', "id_hip74943"),
        ('identifier:"BD+70 1123"', "id_bd70"),
        ('title:"New Pulsating Stars Detected in EA-type Eclipsing-binary Systems Based on TESS Data"', "title_shi"),
        ('author:"Chen, X." year:2022 title:"delta Scuti Pulsators"', "chen_author"),
    ]
    for q, name in ads_queries:
        ads(q, name)

    ids3 = "2274766275128228352,1616781928241415936,2213047255786256000"
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids3})",
        "dr4_acc3",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_multiple_orbits "
        f"WHERE source_id IN ({ids3})",
        "dr4_mult3",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (4761540214820969216,4761540210523636608)",
        "dr4_acc2",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_multiple_orbits "
        "WHERE source_id IN (4761540214820969216,4761540210523636608)",
        "dr4_mult2",
    )
    tap(
        "SELECT column_name FROM tap_schema.columns "
        "WHERE table_name = 'gaiadr4.nss_acceleration_astro'",
        "dr4_acc_cols",
    )

    simbad_ids = [
        "BD+70 1123",
        "HD 136709",
        "TIC 255921197",
        "TIC 202490797",
        "TIC 377278259",
        "TIC 55746262",
        "Gaia DR3 4761540214820969216",
        "HIP 74943",
    ]
    for ident in simbad_ids:
        q = urllib.parse.quote(ident)
        safe = ident.replace(" ", "_").replace("+", "p")
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident={q}&output.format=ASCII",
            SIMBAD_DIR / f"{safe}.txt",
        )
        time.sleep(0.5)

    pages = {
        "arxiv_chen.html": "https://arxiv.org/html/2211.05283",
        "arxiv_chen_abs.html": "https://arxiv.org/abs/2211.05283",
        "arxiv_shi.html": "https://arxiv.org/html/2411.18854",
        "arxiv_shi_abs.html": "https://arxiv.org/abs/2411.18854",
        "villanova_255921197.html": "https://tessebs.villanova.edu/255921197",
        "villanova_202490797.html": "https://tessebs.villanova.edu/202490797",
        "villanova_377278259.html": "https://tessebs.villanova.edu/377278259",
        "villanova_55746262.html": "https://tessebs.villanova.edu/55746262",
        "ph_55746262.html": "https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=55746262",
        "ph_255921197.html": "https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=255921197",
        "ph_202490797.html": "https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=202490797",
        "ph_377278259.html": "https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=377278259",
        "github_search_255921197.html": "https://github.com/search?q=255921197&type=code",
        "github_search_bd70.html": "https://github.com/search?q=%22BD%2B70+1123%22&type=code",
        "zenodo_search_255921197.html": "https://zenodo.org/search?q=255921197",
        "zenodo_search_hd.html": "https://zenodo.org/search?q=%22HD%20136709%22",
        "zenodo_search_bd.html": "https://zenodo.org/search?q=%22BD%2B70%201123%22",
        "zenodo_search_377.html": "https://zenodo.org/search?q=377278259",
        "zenodo_search_gaia.html": "https://zenodo.org/search?q=4761540214820969216",
    }
    page_dir = CACHE / "pages"
    page_dir.mkdir(parents=True, exist_ok=True)
    for name, url in pages.items():
        fetch(url, page_dir / name)
        time.sleep(0.4)


if __name__ == "__main__":
    main()
