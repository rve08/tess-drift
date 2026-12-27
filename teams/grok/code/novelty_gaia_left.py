"""Retry remaining Gaia TAP queries, 3 IDs per request, one request at a time."""
from __future__ import annotations

import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "novelty" / "gaia_left"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}


def tap(query, dest):
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    req = urllib.request.Request(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        data=data,
        headers={**UA, "Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            dest.write_bytes(raw)
            return resp.status, raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        dest.write_text(f"HTTP {exc.code}\n{body[:4000]}", encoding="utf-8")
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        msg = type(exc).__name__ + ": " + str(exc)
        dest.write_text(msg, encoding="utf-8")
        return None, msg


def main():
    jobs = [
        (
            "dr3_src_b0",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(2137780359106512640,1149198218934709632,4765834696783378816)",
        ),
        (
            "dr3_src_b1",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(1429924904966731392,4761540210523636608,2130107726449834496)",
        ),
        (
            "dr3_src_b2",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(1121970222221461120,542114173716096000,5265856885329446400)",
        ),
        (
            "dr3_src_b3",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(5482799600458794624,4658630187093313664,4642053155197039104)",
        ),
        (
            "dr3_src_b4",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(2213047255786256000,2148619138570994816,1724059113100593920)",
        ),
        (
            "dr3_src_nb",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            "FROM gaiadr3.gaia_source WHERE source_id IN "
            "(4761540214820969216,4761540214820236032,5282020775706772736)",
        ),
        (
            "dr3_eb_b1",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            "WHERE source_id IN (1429924904966731392,4761540210523636608,2130107726449834496)",
        ),
        (
            "dr3_eb_b3",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            "WHERE source_id IN (5482799600458794624,4658630187093313664,4642053155197039104)",
        ),
        (
            "dr3_eb_b4",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            "WHERE source_id IN (2213047255786256000,2148619138570994816,1724059113100593920)",
        ),
        (
            "dr3_nss_b0",
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
            "WHERE source_id IN (2137780359106512640,1149198218934709632,4765834696783378816)",
        ),
        (
            "dr3_nss_tyumi",
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
            "WHERE source_id IN (1724059113100593920,2148619138570994816,2213047255786256000)",
        ),
        (
            "dr4_eb_b0",
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            "WHERE source_id IN (2137780359106512640,1149198218934709632,4765834696783378816)",
        ),
        (
            "dr4_src_b0",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe "
            "FROM gaiadr4.gaia_source WHERE source_id IN "
            "(2137780359106512640,1149198218934709632,4765834696783378816)",
        ),
        (
            "dr4_src_nb",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe "
            "FROM gaiadr4.gaia_source WHERE source_id IN "
            "(4761540214820969216,4761540214820236032)",
        ),
        (
            "dr4_nss_b0",
            "SELECT source_id, period FROM gaiadr4.nss_two_body_orbit "
            "WHERE source_id IN (2137780359106512640,1149198218934709632,4765834696783378816)",
        ),
        (
            "dr3_cone_557",
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, "
            "DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', 74.9045, -60.9541)) AS dist "
            "FROM gaiadr3.gaia_source WHERE 1=CONTAINS("
            "POINT('ICRS', ra, dec), CIRCLE('ICRS', 74.9045, -60.9541, 0.003)) "
            "ORDER BY dist",
        ),
    ]
    for name, q in jobs:
        status, text = tap(q, CACHE / f"{name}.json")
        print(name, status, text[:180].replace("\n", " "))
        time.sleep(1.2)


if __name__ == "__main__":
    main()
