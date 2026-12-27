"""Second-wave downloads for 62-grok-a: Canli zip, Zenodo retry, papers, Gaia, catalogues."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "two_lookups"
for sub in ("zenodo", "github", "arxiv", "ads", "pages", "gaia", "vizier", "asassn"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/62 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url: str, dest: Path, headers: dict | None = None, timeout: int = 120) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req_headers = {"User-Agent": UA}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def ads(q: str, dest: Path) -> dict:
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi", "rows": 20}
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def tap(query: str, dest: Path) -> dict:
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}).encode()
    req = urllib.request.Request(TAP, data=data, headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "url": "TAP", "bytes": dest.stat().st_size}
    except Exception as exc:
        dest.write_text(json.dumps({"query": query, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": "TAP"}


def main() -> None:
    log = []

    # GitHub archive of every file in the astronomy-records list.
    zip_path = CACHE / "github" / "quantavane-astronomy-records-main.zip"
    log.append(
        fetch(
            "https://github.com/arhancanli/quantavane-astronomy-records/archive/refs/heads/main.zip",
            zip_path,
            timeout=180,
        )
    )
    extract_dir = CACHE / "github" / "repo"
    if zip_path.exists() and zip_path.stat().st_size > 1000:
        try:
            with zipfile.ZipFile(zip_path) as zf:
                zf.extractall(extract_dir)
            log.append({"ok": True, "url": "extract zip", "bytes": zip_path.stat().st_size})
        except Exception as exc:
            log.append({"ok": False, "error": str(exc), "url": "extract zip"})

    log.append(
        fetch(
            "https://raw.githubusercontent.com/arhancanli/quantavane-astronomy-records/main/README.md",
            CACHE / "github" / "README.md",
        )
    )

    zenodo_queries = [
        "Canli",
        "quantavane",
        "Arhan Canli",
        "TIC 396654438",
        "5786621090154074240",
        "DM Sge",
        "TIC 322159738",
        "TIC 270848701",
        "TIC 353151196",
        "KIC 5039441",
        "TIC 170740143",
        "TIC 441738417",
        "TTS-0074",
        "TIC 387107961",
        "Transit Trials",
        "TIC 170185718",
        "TIC 176615103",
        "TIC 187261476",
        "TIC 430002604",
        "TIC 431878376",
    ]
    for q in zenodo_queries:
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)[:80]
        dest = CACHE / "zenodo" / f"retry_{safe}.json"
        url = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "size": 50})
        log.append(fetch(url, dest))
        time.sleep(0.35)

    for aid in ("2604.04004", "2405.12136", "2612.32025", "2612.30798"):
        log.append(fetch(f"https://arxiv.org/html/{aid}", CACHE / "arxiv" / f"{aid}.html", timeout=120))
        time.sleep(0.4)

    ads_queries = {
        "tic_170185718": 'full:"TIC 170185718" OR full:"KIC 1472024"',
        "tic_176615103": 'full:"TIC 176615103" OR full:"176615103"',
        "tic_187261476": 'full:"TIC 187261476" OR full:"187261476"',
        "tic_430002604": 'full:"TIC 430002604" OR full:"430002604"',
        "tic_431878376": 'full:"TIC 431878376" OR full:"431878376"',
        "tts0074_quoted": 'full:"TTS-0074"',
        "transit_trials": 'full:"Transit Trials" AND full:"TTS-0074"',
        "canli_arhan": 'author:"Canli, A" AND year:2026',
    }
    for name, q in ads_queries.items():
        log.append(ads(q, CACHE / "ads" / f"{name}.json"))
        time.sleep(0.35)

    gaia_ids = [
        "5786621090154074240",  # 396654438
        "4515264384911734016",  # DM Sge / 353151196 from earlier grok report; confirm after TAP by TIC position
        "270031882460719360",
        "5329503318496519680",
        "2073575717651114752",
        "1655316649698547456",
        "2071793203160079488",
        "6439558201924841600",
        "3218288096622787712",
        "200346136869087616",
        "2179412645344498944",
        "5714116987015726464",
    ]
    # Query by Gaia id in batches of 3.
    for i in range(0, len(gaia_ids), 3):
        batch = gaia_ids[i : i + 3]
        ids = ",".join(batch)
        n = i // 3
        log.append(
            tap(
                "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
                f"WHERE source_id IN ({ids})",
                CACHE / "gaia" / f"dr4_source_{n}.json",
            )
        )
        time.sleep(0.4)
        log.append(
            tap(
                "SELECT source_id, nss_solution_type, period, period_error "
                f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
                CACHE / "gaia" / f"dr4_nss_{n}.json",
            )
        )
        time.sleep(0.4)
        log.append(
            tap(
                "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
                f"WHERE source_id IN ({ids})",
                CACHE / "gaia" / f"dr4_eb_{n}.json",
            )
        )
        time.sleep(0.4)

    # VizieR VSX and TIC cones / TIC rows. CFA host worked in earlier jobs.
    stars = {
        "396654438": (214.68442258758299, -77.531611945299801),
        "441738417": None,
        "387107961": None,
        "170185718": None,
        "176615103": None,
        "187261476": None,
        "430002604": None,
        "431878376": None,
        "170740143": None,
    }
    # Fill RA/Dec from opened ExoFOP JSON.
    for tic in list(stars):
        info = json.loads((CACHE / "exofop" / f"tic_{tic}.json").read_text(encoding="utf-8"))
        ra = float(info["coordinates"]["ra"])
        dec = float(info["coordinates"]["dec"])
        stars[tic] = (ra, dec)
        log.append(
            fetch(
                "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
                + urllib.parse.urlencode(
                    {
                        "-source": "B/vsx/vsx",
                        "-c": f"{ra} {dec}",
                        "-c.rs": "30",
                    }
                ),
                CACHE / "vizier" / f"vsx_{tic}.tsv",
            )
        )
        time.sleep(0.25)
        log.append(
            fetch(
                f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0&vmag_min=&vmag_max=&amplitude_min=&amplitude_max=&period_min=&period_max=",
                CACHE / "asassn" / f"cone_{tic}.html",
            )
        )
        time.sleep(0.25)

    (CACHE / "fetch2_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"fetch2 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
