"""58-ds2-a: download TESScut cutouts for the three TICs (all sectors)."""
from __future__ import annotations

import pathlib
import time

from astroquery.mast import Tesscut

import triple_lib as tl

OUT = tl.OUT / "cutouts"
OUT.mkdir(parents=True, exist_ok=True)

SECTORS = {
    "421256472": [12, 13, 38, 39, 65, 66, 93, 101],
    "270848701": [8, 9, 35, 36, 62, 63],
    "353151196": [14, 40, 54, 80, 81],
}

for tic, secs in SECTORS.items():
    dest = OUT / tic
    dest.mkdir(exist_ok=True)
    for sec in secs:
        f = dest / f"s{sec:04d}.fits"
        if f.exists() and f.stat().st_size > 10000:
            print("cached", tic, sec, f.stat().st_size, flush=True)
            continue
        for attempt in range(3):
            try:
                out = Tesscut.get_cutouts(coordinates=f"{tl.RA[tic]} {tl.DEC[tic]}",
                                          size=11, sector=sec)
                if not out:
                    raise RuntimeError("empty cutout list")
                out[0].writeto(f, overwrite=True)
                print("done", tic, sec, f.stat().st_size, flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print("retry", tic, sec, repr(exc)[:200], flush=True)
                time.sleep(5 * (attempt + 1))
