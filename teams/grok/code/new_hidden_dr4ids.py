"""Confirm Gaia DR4 ids and open IBVS 4895 HTML. Short stdout."""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars2.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def tap(sql: str, name: str) -> None:
    dest = CACHE / "gaia" / f"{name}.json"
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


def main() -> None:
    for s in STARS:
        ra = s["ra"].lstrip("0") or "0"
        dec = s["dec"]
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.003))",
            f"dr4_cone_{s['tic']}",
        )
        time.sleep(0.4)
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary WHERE source_id = 5383865857727257856",
        "dr4_eb_152",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id = 5383865857727257856",
        "dr4_nss_152",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, semi_amplitude_primary "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id = 6781133240123828608",
        "dr4_nss_926_k1",
    )
    for url, name in (
        ("https://ibvs.konkoly.hu/pub/ibvs/4801/4895.pdf", "ibvs4895b.pdf"),
        ("http://ibvs.konkoly.hu/cgi-bin/IBVS?4895", "ibvs4895.html"),
        ("https://articles.adsabs.harvard.edu/pdf/2000IBVS.4895....1K", "ibvs4895_adsabs.pdf"),
        ("https://ui.adsabs.harvard.edu/link_gateway/2000IBVS.4895....1K/ADS_PDF", "ibvs4895_gw.pdf"),
    ):
        fetch(url, CACHE / "pages" / name)
    print("done dr4ids", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
