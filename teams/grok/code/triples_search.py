"""ADS/arXiv/Gaia/ExoFOP/VSX searches for 9-novelty-triples. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triples"
for sub in ("ads", "arxiv", "gaia", "exofop", "pages", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = ["155168028", "445629492", "321147653", "278352276", "13968858"]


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
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, body[:220].replace("\n", " "))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120])
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")
    print("TAP", name, "FAIL", last)


def main() -> None:
    ads('title:"Detection of delta Scuti Pulsators in the Eclipsing Binaries Observed by TESS"', "control_chen")
    ads('title:"V498 Cyg"', "title_v498")
    ads('title:"BV CMi"', "title_bvcmi")
    ads('title:"V498 Cygni"', "title_v498ni")
    for tic in TICS:
        ads(f'full:"{tic}"', f"full_{tic}")
        ads(f'full:"TIC {tic}"', f"full_tic_{tic}")

    arxiv_qs = [f"all:{tic}" for tic in TICS] + [
        'all:"BV CMi"',
        'all:"V498 Cyg"',
        'all:"V498 Cygni"',
    ]
    summary = []
    for q in arxiv_qs:
        url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": 0, "max_results": 5}
        )
        dest = CACHE / "arxiv" / (q.replace(":", "_").replace('"', "").replace(" ", "_") + ".xml")
        fetch(url, dest)
        summary.append({"q": q, "file": dest.name, "bytes": dest.stat().st_size})
        time.sleep(0.4)
    (CACHE / "arxiv" / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"{tic}.json",
        )
        fetch(
            f"https://tessebs.villanova.edu/{tic}",
            CACHE / "pages" / f"villanova_{tic}.html",
        )
        fetch(
            f"https://zenodo.org/api/records?q={tic}&size=5",
            CACHE / "zenodo" / f"{tic}.json",
        )
        time.sleep(0.3)

    # Gaia IDs filled after ExoFOP; query the job IDs plus BV CMi / V498 / 278 if ExoFOP gives them.
    ids = [
        "1931502219567603456",
        "458889050537771648",
    ]
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({','.join(ids)})",
        "dr3_source_job",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids)})",
        "dr4_source_job",
    )
    tap(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({','.join(ids)})",
        "dr3_nss_job",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity, inclination "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(ids)})",
        "dr4_nss_job",
    )

    pages = {
        "vsx_bvcmi.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=BV%20CMi&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=5",
        "vsx_v498.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=V498%20Cyg&-out=Name,Type,Period,RAJ2000,DEJ2000&-out.max=5",
        "arxiv_2201.02516.html": "https://arxiv.org/html/2201.02516",
        "github_155.html": "https://github.com/search?q=155168028&type=repositories",
        "github_445.html": "https://github.com/search?q=445629492&type=repositories",
        "github_bvcmi.html": "https://github.com/search?q=BV+CMi&type=repositories",
        "github_278.html": "https://github.com/search?q=278352276&type=repositories",
        "github_v498.html": "https://github.com/search?q=V498+Cyg&type=repositories",
    }
    for name, url in pages.items():
        fetch(url, CACHE / "pages" / name, timeout=70)
        time.sleep(0.35)


if __name__ == "__main__":
    main()
