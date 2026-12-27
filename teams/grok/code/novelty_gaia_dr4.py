"""Gaia DR4 TAP: EB, source, NSS. 3 IDs per request."""
from __future__ import annotations

import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "novelty" / "gaia_dr4"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}

BATCHES = [
    ["2137780359106512640", "1149198218934709632", "4765834696783378816"],
    ["1429924904966731392", "4761540210523636608", "2130107726449834496"],
    ["1121970222221461120", "542114173716096000", "5265856885329446400"],
    ["5482799600458794624", "4658630187093313664", "4642053155197039104"],
    ["2213047255786256000", "2148619138570994816", "1724059113100593920"],
    ["4761540214820969216", "4761540214820236032"],
]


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
        with urllib.request.urlopen(req, timeout=50) as resp:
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
    for i, batch in enumerate(BATCHES):
        idlist = ",".join(batch)
        q = (
            "SELECT source_id, frequency, global_ranking, derived_primary_ecl_depth, "
            "derived_secondary_ecl_depth "
            f"FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({idlist})"
        )
        status, text = tap(q, CACHE / f"eb_{i}.json")
        print("eb", batch, status, text[:160].replace("\n", " "))
        time.sleep(0.6)
        q2 = (
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star "
            f"FROM gaiadr4.gaia_source WHERE source_id IN ({idlist})"
        )
        status2, text2 = tap(q2, CACHE / f"src_{i}.json")
        print("src", batch, status2, text2[:120].replace("\n", " "))
        time.sleep(0.6)
        q3 = (
            "SELECT source_id, nss_solution_type, period "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({idlist})"
        )
        status3, text3 = tap(q3, CACHE / f"nss_{i}.json")
        print("nss", batch, status3, text3[:120].replace("\n", " "))
        time.sleep(0.6)

    # DR3 NSS extras for flagged stars
    for name, q in [
        (
            "nss_acc",
            "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
            "WHERE source_id IN (542114173716096000,5265856885329446400,1724059113100593920)",
        ),
        (
            "nss_nl",
            "SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro "
            "WHERE source_id IN (542114173716096000,5265856885329446400,1724059113100593920)",
        ),
        (
            "eb_retry_b1",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN "
            "(1429924904966731392,4761540210523636608,2130107726449834496)",
        ),
        (
            "eb_retry_b3",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN "
            "(5482799600458794624,4658630187093313664,4642053155197039104)",
        ),
        (
            "eb_retry_b4",
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN "
            "(2213047255786256000,2148619138570994816,1724059113100593920)",
        ),
    ]:
        status, text = tap(q, CACHE / f"{name}.json")
        print(name, status, text[:160].replace("\n", " "))
        time.sleep(0.6)


if __name__ == "__main__":
    main()
