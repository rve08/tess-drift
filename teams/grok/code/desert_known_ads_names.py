"""ADS searches on opened VSX and SIMBAD names. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
UA = "tess-drift-grok/70 (research lookup)"

QUERIES = {
    "v551_dra.json": 'full:"V551 Dra" OR full:"V0551 Dra" OR full:"V* V551 Dra"',
    "nsvs_2827877.json": 'full:"NSVS 2827877"',
    "asassn_141.json": 'full:"ASASSN-V J055651.84-740010.3"',
    "asassn_331.json": 'full:"ASASSN-V J215940.99+683544.7"',
    "nsvs_2606605.json": 'full:"NSVS 2606605"',
    "tyc_3881.json": 'full:"TYC 3881-579-1" OR full:"TYC 3881-00579-1"',
    "1rxs_207.json": 'full:"1RXS J162743.9+564557"',
    "desert_wuma.json": 'abs:("W UMa" OR "W Uma" OR "contact binary" OR "contact binaries") AND abs:(desert OR gap OR deficit) AND year:2018-2026',
    "period_gap_contact.json": 'abs:contact AND abs:(tertiary OR triple) AND abs:(period OR companion) AND abs:(40 OR 50 OR 100) AND year:2024-2026',
    "holl_eb_dr4.json": 'author:"Holl" AND abs:eclipsing AND year:2025-2026',
    "dr4_known_issues.json": 'abs:"Gaia DR4" AND abs:("known issues" OR "eclipsing binary") AND year:2026',
}


def ads(q: str, dest: Path) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi", "rows": 30}
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Authorization": f"Bearer {TOKEN}"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "bytes": dest.stat().st_size}
    except Exception as exc:
        dest.write_text(json.dumps({"q": q, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc)}


def main() -> None:
    log = []
    for name, q in QUERIES.items():
        rec = ads(q, CACHE / "ads" / name)
        rec["name"] = name
        rec["q"] = q
        log.append(rec)
        print(name, rec.get("ok"), rec.get("error", ""))
        time.sleep(0.35)
    (CACHE / "ads_names_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
