"""First-wave lookups for 16-novelty-bright-ones. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "vizier", "archives"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = (
    "321147653",
    "113923709",
    "130688176",
    "57917637",
    "24886311",
    "288623219",
    "200769617",
    "58038690",
)


def ads(q: str, name: str, rows: int = 20) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,year,author,identifier",
            "rows": rows,
            "start": 0,
        }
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
        ads(f'abs:"{tic}" OR full:"{tic}"', f"num_{tic}")
        fetch(
            "http://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": f'all:"TIC {tic}"', "max_results": 8}),
            CACHE / "arxiv" / f"tic{tic}.xml",
            timeout=45,
        )
        time.sleep(0.4)

    ads('full:"BV CMi"', "bv_full")
    ads('abs:"BV CMi" OR title:"BV CMi"', "bv_abs")
    ads('full:"HIP 38987" OR abs:"HIP 38987"', "hip38987")
    ads('full:"HD 65396" OR abs:"HD 65396"', "hd65396")
    ads('full:"HD 65241" OR abs:"HD 65241"', "hd65241")
    ads('full:"BD+06 1840" OR full:"BD+06 1840"', "bd1840")
    ads('full:"TYC 189-657-1" OR full:"TYC 0189-00657-1"', "tyc189")
    ads('full:"321147653"', "tic321_full")
    ads('full:"BV CMi" AND (full:triple OR full:"third light" OR full:"third body")', "bv_triple")
    ads('full:"HD 65396" AND (full:triple OR full:"third light" OR full:spectroscopic)', "hd_triple")
    ads('full:"BV CMi" AND (full:ELODIE OR full:HARPS OR full:UVES OR full:HERMES OR full:SB9)', "bv_spec")
    ads('author:"Pourbaix" AND full:"HD 65396"', "sb9_hd")
    ads('full:"Gaia" AND full:"long-period" AND full:"eclipsing" AND (full:DR3 OR full:DR4)', "gaia_lpeb")
    ads('title:"long-period eclipsing" AND abs:Gaia', "lpeb_title")
    ads('abs:"eclipsing binaries" AND abs:"Gaia DR3" AND abs:"long period"', "lpeb_dr3")
    ads('full:"113923709" OR full:"130688176" OR full:"57917637"', "tics_a")
    ads('full:"24886311" OR full:"288623219" OR full:"200769617" OR full:"58038690"', "tics_b")

    fetch(
        "http://export.arxiv.org/api/query?"
        + urllib.parse.urlencode({"search_query": 'all:"BV CMi"', "max_results": 8}),
        CACHE / "arxiv" / "bvcmi.xml",
        timeout=45,
    )
    fetch(
        "http://export.arxiv.org/api/query?"
        + urllib.parse.urlencode({"search_query": 'all:"HD 65396"', "max_results": 8}),
        CACHE / "arxiv" / "hd65396.xml",
        timeout=45,
    )
    fetch(
        "http://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {"search_query": 'all:"long-period eclipsing" AND all:Gaia', "max_results": 10}
        ),
        CACHE / "arxiv" / "lpeb_gaia.xml",
        timeout=45,
    )

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&HD=65396&-out.max=10",
        CACHE / "vizier" / "sb9_hd65396.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&HD=65241&-out.max=10",
        CACHE / "vizier" / "sb9_hd65241.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=III/135A/catalog&HD=65396&-out=HD,DM,SpType,Vmag&-out.max=3",
        CACHE / "vizier" / "hd_65396.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=III/135A/catalog&HD=65241&-out=HD,DM,SpType,Vmag&-out.max=3",
        CACHE / "vizier" / "hd_65241.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/gcvs/gcvs_cat&GCVS=BV%20CMi&-out.max=3",
        CACHE / "vizier" / "gcvs_bvcmi.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=38987&-out.max=3",
        CACHE / "vizier" / "hip_38987.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=BV%20CMi&-out.max=5",
        CACHE / "vizier" / "vsx_bvcmi.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/wds/wds&WDS=07588%2B0537&-out.max=10",
        CACHE / "vizier" / "wds_07588.tsv",
    )


if __name__ == "__main__":
    main()
