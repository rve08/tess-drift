"""First-wave downloads for 70-grok-a. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import tarfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "desert_known"
for sub in (
    "exofop",
    "arxiv",
    "ads",
    "zenodo",
    "gaia",
    "vizier",
    "simbad",
    "asassn",
    "pages",
    "canli",
):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/70 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
TICS = [
    "207496306",
    "141621375",
    "331549024",
    "144767136",
    "137752520",
    "365680941",
    "462488564",
    "264218477",
    "307047854",
    "267897033",
]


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


def ads(q: str, dest: Path, rows: int = 25) -> dict:
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi,arxiv_class", "rows": rows}
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def main() -> None:
    log = []

    for tic in TICS:
        log.append(fetch(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", CACHE / "exofop" / f"tic_{tic}.json"))
        time.sleep(0.3)

    islam_urls = {
        "abs.html": "https://arxiv.org/abs/2612.32025",
        "html.html": "https://arxiv.org/html/2612.32025",
        "pdf.pdf": "https://arxiv.org/pdf/2612.32025",
        "eprint.bin": "https://arxiv.org/e-print/2612.32025",
        "src.html": "https://arxiv.org/html/2612.32025v1",
    }
    for name, url in islam_urls.items():
        log.append(fetch(url, CACHE / "arxiv" / f"islam_{name}", timeout=180))
        time.sleep(0.4)

    eprint = CACHE / "arxiv" / "islam_eprint.bin"
    extract = CACHE / "arxiv" / "islam_src"
    extract.mkdir(parents=True, exist_ok=True)
    if eprint.exists() and eprint.stat().st_size > 200:
        raw = eprint.read_bytes()[:4]
        try:
            if raw[:2] == b"\x1f\x8b" or eprint.stat().st_size > 1000:
                try:
                    with tarfile.open(eprint, "r:*") as tf:
                        tf.extractall(extract)
                    log.append({"ok": True, "url": "extract islam tar", "bytes": eprint.stat().st_size})
                except Exception:
                    try:
                        with zipfile.ZipFile(eprint) as zf:
                            zf.extractall(extract)
                        log.append({"ok": True, "url": "extract islam zip", "bytes": eprint.stat().st_size})
                    except Exception as exc:
                        log.append({"ok": False, "error": str(exc), "url": "extract islam"})
        except Exception as exc:
            log.append({"ok": False, "error": str(exc), "url": "extract islam"})

    for recid, tag in (("24817706", "taubenheim"), ("24946743", "badul")):
        log.append(fetch(f"https://zenodo.org/api/records/{recid}", CACHE / "zenodo" / f"{tag}_{recid}.json"))
        time.sleep(0.3)
        log.append(fetch(f"https://zenodo.org/records/{recid}", CACHE / "zenodo" / f"{tag}_{recid}.html"))
        time.sleep(0.3)

    for tic in TICS:
        log.append(ads(f'TIC {tic} OR "TIC {tic}" OR {tic}', CACHE / "ads" / f"tic_{tic}.json"))
        time.sleep(0.35)
        q = urllib.parse.urlencode({"search_query": f"all:{tic}", "start": 0, "max_results": 20})
        log.append(fetch(f"http://export.arxiv.org/api/query?{q}", CACHE / "arxiv" / f"search_{tic}.xml"))
        time.sleep(0.35)

    # Part (b) and (c) first searches.
    partb = [
        'abs:"W UMa" AND abs:desert AND year:2026',
        'abs:"contact binar" AND abs:desert AND year:2026',
        'abs:"period desert" AND year:2026',
        'abs:"40" AND abs:"150" AND abs:contact AND abs:Gaia AND year:2026',
        'title:"Gaia" AND abs:"eclipsing" AND abs:tertiary AND year:2026',
        "Holl AND Gaia AND eclipsing AND year:2026",
        'abs:"vari_eclipsing_binary"',
        'full:"vari_eclipsing_binary" AND full:"nss_two_body_orbit"',
    ]
    for i, q in enumerate(partb):
        log.append(ads(q, CACHE / "ads" / f"partbc_{i}.json", rows=30))
        time.sleep(0.35)

    arxiv_bc = [
        'all:"W UMa desert" OR all:"period desert" OR all:"contact binary desert"',
        "all:2612.32025",
        'all:"Gaia DR4" AND all:eclipsing AND all:period',
        "all:Holl AND all:Gaia AND all:eclipsing AND all:2026",
    ]
    for i, q in enumerate(arxiv_bc):
        qq = urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": 20})
        log.append(fetch(f"http://export.arxiv.org/api/query?{qq}", CACHE / "arxiv" / f"partbc_{i}.xml"))
        time.sleep(0.4)

    (CACHE / "fetch1_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch1 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
