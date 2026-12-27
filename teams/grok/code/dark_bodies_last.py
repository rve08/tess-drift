"""Last lookups for 10-novelty-dark-bodies: Islam zip, Gaia retries, leftover catalogues."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_bodies"
for sub in ("gaia", "pages", "zenodo", "vizier"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDIA = "https://vizier.idia.ac.za/viz-bin/asu-tsv"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS_C = "6509024934249557376,2879521967035566208"
IDS_ALL = (
    "6509024934249557376,5546912746259067264,2029046561868052992,"
    "2879521967035566208,1920862417342740096,5331803947790932224"
)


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
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({IDS_C})",
        "dr4_source_c",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({IDS_ALL})",
        "dr3_eb_all",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id=1920862417342740224",
        "dr4_nss_neigh",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax, pmra, pmdec "
        "FROM gaiadr3.gaia_source WHERE source_id IN (1920862417342740096,1920862417342740224)",
        "dr3_455_pair",
    )

    vizier(
        IDIA + "?-source=B/vsx/vsx&Name=V0707%20And&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=5",
        "vsx_v0707.tsv",
    )
    vizier(
        IDIA + "?-source=B/vsx/vsx&Name=Gaia%20DR3%201920862417342740096&-out=Name,Type,Period&-out.max=5",
        "vsx_455_name.tsv",
    )
    vizier(
        IDIA + "?-source=B/gcvs/gcvs_rem&GCVS=DV%20Gru&-out.max=5",
        "gcvs_rem_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=B/sb9/main&HIP=109642&-out.max=5",
        "sb9_hip.tsv",
    )
    vizier(
        IDIA + "?-source=B/sb9/main&HD=210572&-out.max=5",
        "sb9_hd.tsv",
    )
    vizier(
        IDIA + "?-source=J/MNRAS/529/4840&-out.max=3",
        "wdbp10_head.tsv",
    )
    vizier(
        IDIA + "?-source=J/MNRAS/552/stag1766&-out.max=3",
        "wdbp11_head.tsv",
    )
    vizier(
        IDIA + "?-source=II/312/ais&-c=333.16158-54.29125&-c.rs=20&-out.max=5",
        "galex_mis_dvgru.tsv",
    )
    vizier(
        IDIA + "?-source=II/312/ais&-c=356.84398+39.29933&-c.rs=20&-out.max=5",
        "galex_mis_455.tsv",
    )
    vizier(
        IDIA + "?-source=I/358/veb&Source=5331803947790932224&-out.max=3",
        "gaia_veb_307.tsv",
    )

    fetch(
        "https://zenodo.org/api/records/25408167/files/r10_zenodo_v3.zip/content",
        CACHE / "zenodo" / "r10_zenodo_v3.zip",
        timeout=120,
    )
    zpath = CACHE / "zenodo" / "r10_zenodo_v3.zip"
    if zpath.exists() and zpath.stat().st_size > 1000:
        out = CACHE / "zenodo" / "islam_zip"
        out.mkdir(exist_ok=True)
        try:
            with zipfile.ZipFile(zpath) as zf:
                zf.extractall(out)
                print("ZIP", len(zf.namelist()), flush=True)
                for name in zf.namelist():
                    print("ZIPFILE", name, flush=True)
        except Exception as exc:  # noqa: BLE001
            print("ZIP FAIL", type(exc).__name__, str(exc)[:140], flush=True)

    fetch("https://www.astrouw.edu.pl/asas/data/Vars.E", CACHE / "pages" / "asas_vars_e.txt")
    fetch("https://arxiv.org/html/2204.12952", CACHE / "pages" / "arxiv_kahraman.html")
    fetch(
        "https://arxiv.org/api/query?search_query=all:%22DV+Gru%22&start=0&max_results=5",
        CACHE / "pages" / "arxiv_dvgru_retry2.xml",
    )


if __name__ == "__main__":
    main()
