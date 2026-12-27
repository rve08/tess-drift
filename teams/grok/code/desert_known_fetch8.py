"""Open remaining papers and retry Harvard SIMBAD / ADS Tang abstract."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
UA = "tess-drift-grok/70 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "")


def fetch(url: str, dest: Path, headers: dict | None = None, timeout: int = 180) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def main() -> None:
    log = []
    papers = {
        "zasche_2205.html": "https://arxiv.org/html/2205.03934",
        "fabricius_2612.html": "https://arxiv.org/html/2612.02792",
        "clusters_2612.html": "https://arxiv.org/html/2612.03738",
    }
    for name, url in papers.items():
        log.append(fetch(url, CACHE / "papers" / name))
        time.sleep(0.4)

    if TOKEN:
        q = urllib.parse.urlencode(
            {
                "q": "bibcode:2025NewA..11702357T",
                "fl": "bibcode,title,abstract,author,year,identifier,doi",
                "rows": "5",
            }
        )
        log.append(
            fetch(
                "https://api.adsabs.harvard.edu/v1/search/query?" + q,
                CACHE / "ads" / "tang_2025.json",
                headers={"Authorization": "Bearer " + TOKEN},
            )
        )
    else:
        log.append({"ok": False, "error": "ADS_TOKEN missing", "url": "ADS Tang"})

    for ident, dest in [
        ("Gaia DR3 2169977701707489024", CACHE / "simbad" / "harvard_gaia_365680941.txt"),
        ("TIC 365680941", CACHE / "simbad" / "harvard_tic_365680941.txt"),
        ("2MASS J20483599+5121311", CACHE / "simbad" / "harvard_2mass_365680941.txt"),
        ("TIC 144767136", CACHE / "simbad" / "harvard_tic_144767136.txt"),
        ("TIC 462488564", CACHE / "simbad" / "harvard_tic_462488564.txt"),
        ("TIC 307047854", CACHE / "simbad" / "harvard_tic_307047854.txt"),
    ]:
        url = "https://simbad.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": ident, "output.format": "ASCII"}
        )
        log.append(fetch(url, dest))
        time.sleep(0.8)

    (CACHE / "fetch8_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch8 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
