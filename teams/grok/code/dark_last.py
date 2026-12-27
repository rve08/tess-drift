"""Last lookups for 6-dark-stars-novelty: Zenodo CSVs, Gaia retry, Kepler EB, CY Ari paper."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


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
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__)
            time.sleep(3 + attempt * 3)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )


def main() -> None:
    fetch(
        "https://zenodo.org/api/records/25047082/files/gaia_dr4_compact_triple_bh_impostors_catalog_v1.0.0.csv/content",
        CACHE / "zenodo" / "doos_catalog.csv",
    )
    fetch(
        "https://zenodo.org/api/records/24817706/files/gaia_dr4_etv_triples_19systems.csv/content",
        CACHE / "zenodo" / "taubenheim_19.csv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/ApJS/208/4/table1&KIC=6936699&-out=KIC,Period,Morph&-out.max=3",
        CACHE / "pages" / "kepler_prsa.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/151/68/catalog&KIC=6936699&-out.max=3",
        CACHE / "pages" / "kepler_kirk_catalog.tsv",
    )
    fetch(
        "https://arxiv.org/html/2512.20087",
        CACHE / "pages" / "arxiv_2512_html_retry.html",
    )
    fetch(
        "https://ui.adsabs.harvard.edu/abs/2026ApJ...998..155X/abstract",
        CACHE / "pages" / "ads_xiao2026.html",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr3_nss_retry",
    )
    tap(
        "SELECT source_id, parallax, parallax_error, phot_g_mean_mag, ruwe, non_single_star "
        "FROM gaiadr3.gaia_source WHERE source_id IN "
        "(2102510053312028928, 5600387288122406144)",
        "dr3_plx_retry",
    )


if __name__ == "__main__":
    main()
