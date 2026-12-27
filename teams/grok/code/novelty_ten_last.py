"""Last lookups for 37-grok-novelty-ten. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_ten"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
GIANT = "5593826360487373696"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, timeout: int = 45) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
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


def tap(url: str, sql: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith(("{", "<")):
        print("TAP", dest.name, "skip", flush=True)
        return
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", dest.name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.7)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", dest.name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", dest.name, "FAIL", flush=True)


def ads(q: str, name: str, rows: int = 12) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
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
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def main() -> None:
    print("start novelty_ten_last", flush=True)
    vizier("IV/38/tic", "TIC=150085705", "tic_150085705")
    vizier("J/AJ/151/68/table1", "KIC=9842072", "kirk2016_9842072")
    vizier("V/133/kic", "KIC=9842072", "kic_9842072")
    vizier("J/ApJS/208/4", "KIC=9842072", "kirk2013_9842072")
    tap(
        TAP,
        "SELECT source_id, best_class_name FROM gaiadr4.vari_classifier_result "
        f"WHERE source_id = {GIANT}",
        CACHE / "gaia" / "dr4_class_giant.json",
    )
    tap(
        TAP,
        "SELECT * FROM gaiadr4.vari_summary WHERE source_id = " + GIANT,
        CACHE / "gaia" / "dr4_summary_giant.json",
    )
    tap(
        TAP,
        "SELECT source_id, frequency FROM gaiadr4.vari_long_period_variable "
        f"WHERE source_id = {GIANT}",
        CACHE / "gaia" / "dr4_lpv_giant.json",
    )
    tap(
        TAP,
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id = {GIANT}",
        CACHE / "gaia" / "dr4_eb_giant.json",
    )
    ids = ",".join("'" + s["tic"] + "'" for s in STARS)
    tap(
        SIMBAD_TAP,
        "SELECT b.main_id, b.otype, i.id FROM ident AS i JOIN basic AS b ON i.oidref = b.oid "
        f"WHERE i.id IN ({','.join(repr('TIC ' + s['tic']) for s in STARS)})",
        CACHE / "simbad" / "tap_tics.json",
    )
    tap(
        SIMBAD_TAP,
        "SELECT b.main_id, b.otype, i.id FROM ident AS i JOIN basic AS b ON i.oidref = b.oid "
        f"WHERE i.id = 'Gaia DR3 {GIANT}' OR i.id = 'TIC 150085705'",
        CACHE / "simbad" / "tap_giant.json",
    )
    ads(
        'year:2026 AND (abs:"black hole" OR abs:"black holes") AND (abs:"Gaia DR4" OR abs:"Gaia Data Release 4")',
        "dr4_bh_2026",
        rows=15,
    )
    ads('full:"ASASSN-V J074823.43-342305.3" OR full:"TIC 150085705" OR full:"2MASS J07482343-3423053"', "giant_names")
    ads('full:"KIC 9842072" OR identifier:"KIC 9842072"', "kic_9842072")
    ads('full:"BX CrB"', "bx_crb")
    print("done novelty_ten_last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
