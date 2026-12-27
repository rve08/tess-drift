"""Finish remaining opened-page checks for 16-novelty-bright-ones. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones"
for sub in ("ads", "gaia", "pages", "vizier", "archives"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def ads(q: str, name: str, rows: int = 10, fl: str = "bibcode,title,year,author,identifier,abstract") -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode({"q": q, "fl": fl, "rows": rows, "start": 0})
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
            "docs": payload.get("response", {}).get("docs", []),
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
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (3095637127870898688)",
        "dr4_acc_bv_ok",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        "WHERE source_id IN (3095637127870898688)",
        "dr4_nss_bv",
    )
    tap(
        "SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.nss%'",
        "dr4_nss_tables",
    )

    ads("bibcode:2009KPCB...25..115Z", "zakirov_abs")
    ads('full:"V0/N" AND (full:"BV CMi" OR full:"HD 65396" OR full:"HIP 38987")', "v0n_bv")
    ads('abs:"BV CMi" OR abs:"HD 65396" OR abs:"HIP 38987"', "bv_abs_retry")
    ads('full:"38987" AND (full:HIP OR full:Hipparcos) AND full:CMi', "hip38987_cmi")

    fetch(
        "https://link.springer.com/content/pdf/10.3103/S0884591309030015.pdf",
        CACHE / "pages" / "zakirov2009.pdf",
    )
    fetch(
        "https://link.springer.com/article/10.3103/S0884591309030015",
        CACHE / "pages" / "zakirov_springer.html",
    )
    fetch(
        "https://doi.org/10.3103/S0884591309030015",
        CACHE / "pages" / "zakirov_doi.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/other/KFNT/25.115&-out.max=20",
        CACHE / "vizier" / "zakirov_table.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&-c=119.688213+5.623261&-c.rs=60&-out.max=10",
        CACHE / "vizier" / "sb9_cone60.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&Name=HIP*38987&-out.max=5",
        CACHE / "vizier" / "sb9_name_hip.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/orbits&-c=119.688213+5.623261&-c.rs=60&-out.max=10",
        CACHE / "vizier" / "sb9_orbits_cone.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&HD=65396&-out.max=5",
        CACHE / "vizier" / "sb9_hdcol.tsv",
    )

    fetch(
        "http://archive.eso.org/tap_obs/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
        + urllib.parse.quote(
            "SELECT TOP 20 target_name, instrument_name, dp_id, t_exptime "
            "FROM ivoa.ObsCore WHERE target_name LIKE '%65396%' OR target_name LIKE '%38987%' "
            "OR target_name LIKE '%BV CMi%'"
        ),
        CACHE / "archives" / "eso_tap_bv.csv",
    )
    fetch(
        "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/gsky/GSkyServlet?target=HD%2065396",
        CACHE / "archives" / "cadc_hd65396.html",
    )
    fetch(
        "https://polarbase.irap.omp.eu/api/observations?object=HD65396",
        CACHE / "archives" / "polarbase_hd65396.json",
    )

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AcA/64/177&-c=113.776408-32.434633&-c.rs=30&-out.max=5",
        CACHE / "vizier" / "ogle_disk_113.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR?-source=OGLE&-out.max=20",
        CACHE / "pages" / "vizier_ogle_find.html",
    )
    fetch(
        "https://arxiv.org/html/2211.00929",
        CACHE / "pages" / "mowlavi_arxiv.html",
    )


if __name__ == "__main__":
    main()
