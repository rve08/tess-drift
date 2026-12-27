"""Remaining lookups for 10-novelty-dark-bodies."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_bodies"
for sub in ("gaia", "pages", "vizier"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDIA = "https://vizier.idia.ac.za/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140], flush=True)


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120], flush=True)
            time.sleep(4 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")


def vizier(url: str, name: str) -> None:
    fetch(url, CACHE / "vizier" / name, timeout=70)
    time.sleep(0.4)


def main() -> None:
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec "
        "FROM gaiadr4.gaia_source WHERE source_id IN "
        "(1920862417342740096,1920862417342740224)",
        "dr4_455_pair",
    )
    vizier(
        IDIA + "?-source=B/sb9/main&-c=333.16158-54.29125&-c.rs=30&-out.max=5",
        "sb9_dvgru_cone.tsv",
    )
    vizier(
        IDIA + "?-source=II/312/mis&-c=333.16158-54.29125&-c.rs=20&-out.max=5",
        "galex_mis_true_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=II/312/mis&-c=356.84398+39.29933&-c.rs=20&-out.max=5",
        "galex_mis_true_455.tsv",
    )
    vizier(
        IDIA + "?-source=II/335/galex_ais&-c=333.16158-54.29125&-c.rs=30&-out.max=5",
        "galex_gr6_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=J/MNRAS/529/4840/tablea1&-out.max=3",
        "wdbp10_a1.tsv",
    )
    vizier(
        IDIA + "?-source=J/MNRAS/529/4840/tablea2&-out.max=3",
        "wdbp10_a2.tsv",
    )
    vizier(
        IDIA + "?-source=J/MNRAS/552/stag1766/table1&-out.max=3",
        "wdbp11_t1.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR-3?-source=J/MNRAS/529/4840",
        CACHE / "pages" / "vizier_wdbp10.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR-3?-source=J/MNRAS/552/stag1766",
        CACHE / "pages" / "vizier_wdbp11.html",
    )
    fetch(
        "https://arxiv.org/html/2212.02903",
        CACHE / "pages" / "arxiv_czavalinga.html",
    )
    fetch(
        "https://arxiv.org/pdf/2212.02903",
        CACHE / "pages" / "arxiv_czavalinga.pdf",
    )
    fetch(
        "https://arxiv.org/html/1907.11927",
        CACHE / "pages" / "arxiv_mellon_retry.html",
    )
    fetch(
        "https://www.aanda.org/articles/aa/pdf/2023/02/aa45300-22.pdf",
        CACHE / "pages" / "cza_aa.pdf",
    )


if __name__ == "__main__":
    main()
