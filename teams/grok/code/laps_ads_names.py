"""ADS queries by 2MASS / ASAS-SN / V498 Cyg names. Token from ADS_TOKEN only."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "ads_names"
CACHE.mkdir(parents=True, exist_ok=True)
EXOFOP = ROOT / "cache" / "laps" / "exofop"
API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,year,doi,identifier"


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def ads_query(q: str) -> dict:
    params = urllib.parse.urlencode({"q": q, "fl": FL, "rows": 10, "sort": "date desc"})
    req = urllib.request.Request(
        f"{API}?{params}", headers={"Authorization": f"Bearer {token()}"}
    )
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            time.sleep(0.22)
            docs = []
            for doc in payload.get("response", {}).get("docs", []):
                docs.append(
                    {
                        "bibcode": doc.get("bibcode"),
                        "title": (doc.get("title") or [None])[0],
                        "year": doc.get("year"),
                    }
                )
            return {"q": q, "numFound": payload.get("response", {}).get("numFound"), "docs": docs}
        except urllib.error.HTTPError as exc:
            last = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            return {"q": q, "error": last}
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    return {"q": q, "error": last}


def names() -> list[tuple[str, str]]:
    out = []
    for path in sorted(EXOFOP.glob("*.json")):
        if path.name == "summary.json":
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        star_names = (payload.get("basic_info") or {}).get("star_names") or ""
        twomass = None
        asassn = None
        tycho = None
        for part in [p.strip() for p in star_names.split(",")]:
            if part.startswith("2MASS "):
                twomass = part
            elif part.startswith("ASASSN"):
                asassn = part
            elif part.startswith("TYC "):
                tycho = part
        if twomass:
            out.append((path.stem, f'full:"{twomass}"'))
            short = twomass.replace("2MASS J", "2MASS ")
            out.append((path.stem, f'full:"{short}"'))
        if asassn:
            out.append((path.stem, f'full:"{asassn}"'))
        if tycho:
            out.append((path.stem, f'full:"{tycho}"'))
    out.extend(
        [
            ("V498", 'full:"V498 Cyg"'),
            ("V498", 'full:"V498 Cygni"'),
            ("V498", 'full:"V498 Cyg" AND (quadruple OR "outer" OR mutual OR LTTE OR period)'),
            ("ASASSN219", 'full:"ASASSN-V J160411.50+430149.1"'),
            ("ASASSN219", 'full:"ASASSN-V J160411.49+430148.8"'),
        ]
    )
    return out


def main() -> None:
    summary = []
    for star, q in names():
        payload = ads_query(q)
        safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in f"{star}_{q}")[:90]
        (CACHE / f"{safe}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        n = payload.get("numFound")
        titles = [f"{d.get('year')} {d.get('bibcode')} {d.get('title')}" for d in payload.get("docs") or []]
        summary.append({"star": star, "q": q, "numFound": n, "error": payload.get("error"), "titles": titles})
        print(f"{star}\t{n}\t{payload.get('error')}\t{q}")
        for t in titles[:4]:
            print("   ", t)
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
