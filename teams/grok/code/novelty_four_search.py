"""First-wave lookups for 19-grok-a-novelty-four. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_four"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "vsx", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = {
    "249892331": None,
    "291145873": None,
    "125787704": None,
    "412074304": None,
    "59453672": None,
    "370440624": None,
    "414026507": None,
}


def ads(q: str, name: str, rows: int = 20) -> None:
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


def fetch(url: str, dest: Path, timeout: int = 80) -> None:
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
    fetch("https://zenodo.org/api/records/25590811", CACHE / "zenodo" / "record_25590811.json")
    fetch("https://zenodo.org/records/25590811", CACHE / "zenodo" / "record_25590811.html")
    fetch("https://zenodo.org/api/records/?q=25590811", CACHE / "zenodo" / "search_id.json")
    fetch(
        "https://zenodo.org/api/records/?q=Stasiulis%20TESS%20eclipses",
        CACHE / "zenodo" / "search_stasiulis.json",
    )

    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
        )
        ads(f'full:"{tic}" OR abs:"{tic}" OR identifier:"TIC {tic}"', f"tic_{tic}")
        ads(f'full:"TIC {tic}"', f"full_tic_{tic}")
        time.sleep(0.1)

    ads('full:"452517621170612352"', "gaia_249")
    ads('full:"1855731952724491520"', "gaia_291")
    ads('full:"249892331"', "bare_249")
    ads('full:"291145873"', "bare_291")
    ads("author:Stasiulis AND year:2026", "stasiulis_2026")
    ads('full:"Zenodo" AND full:"25590811"', "zenodo_ads")
    ads(
        'full:"Gaia DR4" AND (full:"epoch astrometry" OR full:"along-scan" OR full:"single measurement") AND (full:eclipse OR full:eclipsing)',
        "method_dr4",
    )
    ads(
        'full:"Gaia" AND full:"photocentre" AND (full:eclipse OR full:eclipsing) AND (full:orientation OR full:inclination OR full:"position angle")',
        "method_photo",
    )
    ads(
        'abs:"Gaia" AND abs:"epoch astrometry" AND abs:eclipsing',
        "method_epoch",
    )
    ads(
        'full:"mutual inclination" AND (full:"291145873" OR full:"1855731952724491520")',
        "tilt_291",
    )
    ads(
        'full:"249892331" AND (full:triple OR full:"third body" OR full:"190")',
        "triple_249",
    )

    ids = "452517621170612352,1855731952724491520"
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
        "radial_velocity, teff_gspphot FROM gaiadr3.gaia_source "
        f"WHERE source_id IN ({ids})",
        "dr3_src",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "dr3_nss",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        "dr3_eb",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "dr4_nss",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        "dr4_eb",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        "dr4_acc",
    )


if __name__ == "__main__":
    main()
