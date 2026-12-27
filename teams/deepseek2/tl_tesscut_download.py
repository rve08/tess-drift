"""Download TESScut TPF cutouts (11x11 px) for the three three-lead stars."""
from __future__ import annotations

import json
import pathlib
import time

from astroquery.mast import Tesscut

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "changing_leads"
OUT = TEAM / "cache" / "three_leads" / "tesscut"
OUT.mkdir(parents=True, exist_ok=True)
info = json.loads((ROOT / "info.json").read_text())

SECTORS = {"66033395": [7, 34, 88], "19492883": [8, 9, 35, 62, 89, 99],
           "356318101": [25, 26, 52, 53, 79]}

for tic, secs in SECTORS.items():
    dest = OUT / tic
    dest.mkdir(exist_ok=True)
    ra = info[tic]["TIC_ra"]
    dec = info[tic]["TIC_dec"]
    for sec in secs:
        f = dest / f"s{sec:04d}.fits"
        if f.exists() and f.stat().st_size > 10000:
            print("cached", tic, sec, f.stat().st_size, flush=True)
            continue
        for attempt in range(3):
            try:
                out = Tesscut.get_cutouts(coordinates=f"{ra} {dec}", size=11, sector=sec)
                if not out:
                    raise RuntimeError("empty cutout list")
                h = out[0]
                h.writeto(f, overwrite=True)
                print("done", tic, sec, f.stat().st_size, flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print("retry", tic, sec, repr(exc)[:200], flush=True)
                time.sleep(5 * (attempt + 1))
