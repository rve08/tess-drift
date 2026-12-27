"""One ASAS-SN query and download for TIC 276984693 (within 100/day rule)."""
from __future__ import annotations

import json
import pathlib
import time

import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "dark_weight"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
ra, dec = 309.52950372365694, 58.91906834990243
cone = OUT / "asassn_cone_276984693.json"
if cone.exists():
    j = json.loads(cone.read_text())
else:
    r = requests.get(f"{BASE}/stars/cone", params={"ra": ra, "dec": dec, "r": 15}, timeout=60)
    print("cone", r.status_code, flush=True)
    if r.status_code == 429:
        raise SystemExit("ASAS-SN 429; stop")
    r.raise_for_status()
    j = r.json()
    cone.write_text(json.dumps(j), encoding="utf-8")
rows = j.get("rows", [])
print("rows", len(rows), flush=True)
if rows:
    best = min(rows, key=lambda x: float(x.get("sep_arcsec", 999)))
    print("best", {k: best.get(k) for k in ("star_id", "name", "sep_arcsec", "mag", "n_epochs_g", "n_epochs_V")}, flush=True)
    dest = OUT / "asassn_C.csv"
    if not dest.exists():
        r = requests.get(f"{BASE}/stars/{int(best['star_id'])}/lc", params={"format": "csv"}, timeout=300)
        print("lc", r.status_code, len(r.content), flush=True)
        if r.status_code == 429:
            raise SystemExit("ASAS-SN 429; stop")
        r.raise_for_status()
        dest.write_bytes(r.content)
        print("wrote", dest.stat().st_size, flush=True)
    else:
        print("lc exists", dest.stat().st_size, flush=True)
