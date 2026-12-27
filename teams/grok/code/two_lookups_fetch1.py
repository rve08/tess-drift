"""First-wave downloads for 62-grok-a. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "two_lookups"
for sub in ("zenodo", "github", "exofop", "arxiv", "ads", "pages", "gaia"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/62 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()


def fetch(url: str, dest: Path, headers: dict | None = None, timeout: int = 90) -> dict:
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
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi,arxiv_class", "rows": 20}
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def main() -> None:
    log = []

    # Canli Zenodo: every record by this author, plus quoted name searches.
    zenodo_queries = [
        'creators.name:"Canli, Arhan"',
        "Canli Arhan",
        "quantavane",
        '"TIC 396654438"',
        '"5786621090154074240"',
        '"DM Sge"',
        '"TIC 322159738"',
        '"TIC 270848701"',
        '"TIC 353151196"',
        '"KIC 5039441"',
        '"TIC 170740143"',
        '"TIC 441738417"',
        '"TTS-0074"',
        '"TIC 387107961"',
    ]
    for q in zenodo_queries:
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)[:80]
        dest = CACHE / "zenodo" / f"search_{safe}.json"
        url = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "size": 50, "sort": "newest"})
        log.append(fetch(url, dest))
        time.sleep(0.4)

    # GitHub list and API tree.
    log.append(fetch("https://github.com/arhancanli/quantavane-astronomy-records", CACHE / "github" / "repo.html"))
    log.append(
        fetch(
            "https://api.github.com/repos/arhancanli/quantavane-astronomy-records",
            CACHE / "github" / "repo.json",
            headers={"Accept": "application/vnd.github+json"},
        )
    )
    log.append(
        fetch(
            "https://api.github.com/repos/arhancanli/quantavane-astronomy-records/git/trees/main?recursive=1",
            CACHE / "github" / "tree_main.json",
            headers={"Accept": "application/vnd.github+json"},
        )
    )
    log.append(
        fetch(
            "https://api.github.com/repos/arhancanli/quantavane-astronomy-records/git/trees/master?recursive=1",
            CACHE / "github" / "tree_master.json",
            headers={"Accept": "application/vnd.github+json"},
        )
    )
    log.append(fetch("https://api.github.com/users/arhancanli/repos?per_page=100", CACHE / "github" / "user_repos.json"))

    tics = [
        "396654438",
        "353151196",
        "322159738",
        "270848701",
        "170740143",
        "441738417",
        "170185718",
        "387107961",
        "176615103",
        "187261476",
        "430002604",
        "431878376",
    ]
    for tic in tics:
        log.append(fetch(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", CACHE / "exofop" / f"tic_{tic}.json"))
        time.sleep(0.3)

    # Papers named in the job.
    for aid in ("2502.09480", "2402.01486"):
        log.append(fetch(f"https://arxiv.org/html/{aid}", CACHE / "arxiv" / f"{aid}.html", timeout=120))
        log.append(fetch(f"https://arxiv.org/pdf/{aid}.pdf", CACHE / "arxiv" / f"{aid}.pdf", timeout=120))
        time.sleep(0.5)

    # ADS searches for the named stars and TTS-0074.
    ads_queries = {
        "tic_396654438": 'full:"TIC 396654438" OR full:"396654438"',
        "gaia_396": 'full:"5786621090154074240"',
        "dm_sge": 'title:"DM Sge" OR abs:"DM Sge"',
        "tic_322159738": 'full:"TIC 322159738" OR full:"322159738"',
        "tic_270848701": 'full:"TIC 270848701" OR full:"270848701"',
        "kic_5039441": 'full:"KIC 5039441" OR full:"TIC 170740143"',
        "tic_441738417": 'full:"TIC 441738417" OR full:"441738417"',
        "tts0074": 'full:"TTS-0074" OR full:"TTS 0074"',
        "tic_387107961": 'full:"TIC 387107961" OR full:"387107961"',
        "canli": 'author:"Canli" AND year:2026',
    }
    for name, q in ads_queries.items():
        log.append(ads(q, CACHE / "ads" / f"{name}.json"))
        time.sleep(0.4)

    # arXiv API for the named stars.
    arxiv_queries = {
        "tic_396654438": "all:396654438",
        "gaia_396": "all:5786621090154074240",
        "dm_sge": 'all:"DM Sge"',
        "tic_322159738": "all:322159738",
        "tic_270848701": "all:270848701",
        "kic_5039441": "all:5039441",
        "tts0074": "all:TTS-0074",
        "tic_441738417": "all:441738417",
        "tic_387107961": "all:387107961",
    }
    for name, q in arxiv_queries.items():
        url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": 10})
        log.append(fetch(url, CACHE / "arxiv" / f"search_{name}.xml"))
        time.sleep(0.4)

    (CACHE / "fetch1_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"fetch1 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
