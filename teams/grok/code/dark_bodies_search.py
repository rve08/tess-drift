"""ADS/arXiv/Gaia/ExoFOP/VSX searches for 10-novelty-dark-bodies. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_bodies"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = ("265613590", "55253556", "244685313", "396134795", "455725244", "30745962")
IDS_A = "5546912746259067264,2029046561868052992,1920862417342740096"
IDS_B = "1920862417342740224,5331803947790932224"


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author", "rows": 15, "start": 0}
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
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120])
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")


def main() -> None:
    ads('title:"V498 Cyg"', "control_v498")
    ads('full:"DV Gru"', "full_dvgru")
    ads('abs:"DV Gru"', "abs_dvgru")
    ads('full:"V707 And"', "full_v707")
    ads('abs:"V707 And"', "abs_v707")
    ads('full:"HIP 109642"', "full_hip109642")
    for tic in TICS:
        ads(f'full:"{tic}"', f"full_{tic}")
        ads(f'full:"TIC {tic}"', f"full_tic_{tic}")
    ads('full:"5546912746259067264"', "full_gaia552")
    ads('full:"2029046561868052992"', "full_gaia244")
    ads('full:"1920862417342740096"', "full_gaia455")
    ads('full:"5331803947790932224"', "full_gaia307")
    ads("arXiv:2612.32025", "arxiv_islam")
    ads("arXiv:2609.25216", "arxiv_wdbp1")
    ads("arXiv:2403.07985", "arxiv_wdbp2")
    ads('title:"White Dwarf Binary Pathways"', "title_wdbp")

    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"{tic}.json",
        )
        fetch(
            f"https://arxiv.org/api/query?search_query=all:{tic}&start=0&max_results=5",
            CACHE / "arxiv" / f"all_{tic}.xml",
        )
        fetch(
            f"https://tessebs.villanova.edu/{int(tic):011d}",
            CACHE / "pages" / f"villanova_{tic}.html",
        )
        fetch(
            f"https://zenodo.org/api/records?q={tic}&size=5",
            CACHE / "zenodo" / f"{tic}.json",
        )
        time.sleep(0.35)

    fetch(
        'https://arxiv.org/api/query?search_query=all:%22DV+Gru%22&start=0&max_results=5',
        CACHE / "arxiv" / "all_DV_Gru.xml",
    )
    fetch(
        'https://arxiv.org/api/query?search_query=all:%22V707+And%22&start=0&max_results=5',
        CACHE / "arxiv" / "all_V707_And.xml",
    )
    fetch("https://arxiv.org/html/2612.32025", CACHE / "pages" / "arxiv_2612.html")
    fetch("https://arxiv.org/html/2609.25216", CACHE / "pages" / "arxiv_2609.html")
    fetch("https://arxiv.org/html/2403.07985", CACHE / "pages" / "arxiv_2403.html")
    fetch("https://arxiv.org/pdf/2612.32025", CACHE / "pages" / "arxiv_2612.pdf")

    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({IDS_A})",
        "dr3_source_a",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({IDS_B})",
        "dr3_source_b",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({IDS_A})",
        "dr4_source_a",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({IDS_B})",
        "dr4_source_b",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({IDS_A})",
        "dr3_nss_a",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({IDS_B})",
        "dr3_nss_b",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({IDS_A})",
        "dr4_nss_a",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({IDS_B})",
        "dr4_nss_b",
    )


if __name__ == "__main__":
    main()
