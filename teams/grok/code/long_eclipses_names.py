"""ADS and arXiv name searches for the 25 brightest 19-b stars. ADS_TOKEN never printed."""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
UA = {"User-Agent": "tess-drift-grok/1.0"}

# VSX names found in opened cones for the brightest 25, plus catalogue names.
EXTRA = {
    "542812230460690304": ["V1177 Cas", "V1177Cas"],
    "2105415749007167616": ["KIC 8410637", "KID 08410637", "KIC8410637"],
    "5882100996366878464": ["HD 137867"],
    "4999024040540329344": ["HD 4292"],
    "2951838530427041408": ["HD 46246"],
}


def ads_query(token: str, q: str) -> dict:
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 12, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return {
        "q": q,
        "numFound": payload.get("response", {}).get("numFound"),
        "docs": [
            {
                "bibcode": d.get("bibcode"),
                "title": (d.get("title") or [None])[0],
                "year": d.get("year"),
                "abstract": d.get("abstract"),
            }
            for d in payload.get("response", {}).get("docs", [])
        ],
    }


def fetch(url: str, dest: Path, timeout: int = 40) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        return False


def main() -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    stars = list(csv.DictReader(CSV_IN.open(encoding="utf-8")))
    bright = sorted(stars, key=lambda r: float(r["G"]))[:25]
    print("bright", len(bright), flush=True)
    for star in bright:
        gid = star["gaia_dr4"]
        names = []
        if star.get("name"):
            names.append(star["name"])
        if star.get("tic"):
            names.append("TIC " + star["tic"])
        names.extend(EXTRA.get(gid, []))
        names.append("Gaia DR3 " + gid)
        # unique
        seen = []
        for name in names:
            if name and name not in seen:
                seen.append(name)
        recs = []
        for name in seen:
            q = f'abs:"{name}" OR title:"{name}" OR object:"{name}" OR identifier:"{name}"'
            try:
                rec = ads_query(token, q)
            except Exception as exc:  # noqa: BLE001
                rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
            recs.append(rec)
            print("ADS", gid, name, rec.get("numFound"), rec.get("error"), flush=True)
            time.sleep(0.3)
        dest = CACHE / "ads" / f"names_{gid}.json"
        dest.write_text(json.dumps(recs, indent=2), encoding="utf-8")
        aq = " OR ".join(f'all:"{name}"' for name in seen[:4])
        fetch(
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": aq, "start": 0, "max_results": 8}),
            CACHE / "arxiv" / f"names_{gid}.xml",
            timeout=40,
        )
        fetch(
            "https://arxiv.org/search/?"
            + urllib.parse.urlencode({"query": seen[0], "searchtype": "all", "source": "header"}),
            CACHE / "arxiv" / f"html_{gid}.html",
            timeout=40,
        )
    print("done names", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
