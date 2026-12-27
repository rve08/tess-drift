"""Exact archive retries for 16-novelty-bright-ones."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}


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
        "SELECT source_id, solution_type FROM gaiadr4.nss_multiple_orbits "
        "WHERE source_id IN (3095637127870898688)",
        "dr4_mult_bv",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        "WHERE source_id IN (4503619525993051904,3002031816050037632,437467334206860544)",
        "dr3_nss_rest_a",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        "WHERE source_id IN (4265388062393352064,3095637127870898688)",
        "dr3_nss_rest_b",
    )

    q = (
        "SELECT TOP 30 target_name, instrument_name, dp_id, t_exptime "
        "FROM ivoa.ObsCore WHERE "
        "target_name = 'HD 65396' OR target_name = 'HD65396' OR "
        "target_name = 'HIP 38987' OR target_name = 'HIP38987' OR "
        "target_name = 'BV CMi' OR target_name = 'BVCMI'"
    )
    fetch(
        "http://archive.eso.org/tap_obs/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
        + urllib.parse.quote(q),
        CACHE / "archives" / "eso_tap_exact.csv",
    )
    q2 = (
        "SELECT TOP 30 target_name, instrument_name, dp_id "
        "FROM ivoa.ObsCore WHERE instrument_name IN ('HARPS','UVES','FEROS') AND ("
        "target_name LIKE 'HD 65396%' OR target_name LIKE 'HD65396%' OR "
        "target_name LIKE 'HIP 38987%' OR target_name LIKE 'BV CMi%')"
    )
    fetch(
        "http://archive.eso.org/tap_obs/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
        + urllib.parse.quote(q2),
        CACHE / "archives" / "eso_tap_harps.csv",
    )
    fetch(
        "https://articles.adsabs.harvard.edu/pdf/2009KPCB...25..115Z",
        CACHE / "pages" / "zakirov_ads.pdf",
    )
    fetch(
        "https://articles.adsabs.harvard.edu/cgi-bin/nph-iarticle_query?2009KPCB...25..115Z",
        CACHE / "pages" / "zakirov_ads_scan.html",
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=HD+65396&output.format=ASCII",
        CACHE / "pages" / "simbad_hd65396.txt",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR?-source=OGLE-IV%20disk%20eclipsing&-out.max=20",
        CACHE / "pages" / "vizier_ogle_disk.html",
    )
    fetch(
        "http://www.mercator.iac.es/",
        CACHE / "archives" / "mercator_iac.html",
    )


if __name__ == "__main__":
    main()
