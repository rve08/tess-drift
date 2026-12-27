"""ADS checks for named long-period VSX stars. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "long_eclipses" / "ads"
CACHE.mkdir(parents=True, exist_ok=True)


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,abstract", "rows": 8, "start": 0}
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
                    "abstract": d.get("abstract"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    for d in rec.get("docs", [])[:4]:
        print(" ", d.get("year"), d.get("bibcode"), (d.get("title") or "")[:80], flush=True)
    time.sleep(0.35)


def main() -> None:
    ads('full:"V1177 Cas" OR abs:"V1177 Cas"', "name_v1177cas")
    ads('full:"NSV 2975" OR abs:"NSV 2975"', "name_nsv2975")
    ads('full:"KIC 8410637" OR abs:"KIC 8410637" OR full:"KID 08410637"', "name_kic8410637")
    ads('full:"AISV-ID J300.631+43.030"', "name_aisv")
    ads('full:"ASAS J164602+0718.9"', "name_asas164602")


if __name__ == "__main__":
    main()
