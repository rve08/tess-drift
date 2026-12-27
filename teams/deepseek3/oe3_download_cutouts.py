"""63-ds3-a: download own TESScut 15x15 cutouts for the sectors covering the seven dips."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "seven_dips" / "cut"
OUT.mkdir(parents=True, exist_ok=True)
T = [
    ("441738417", 259.09050, 74.10991, [54, 86]),
    ("170185718", 298.06383, 37.00159, [81]),
    ("387107961", 283.90921, -62.48080, [104]),
    ("176615103", 87.54028, -0.61168, [6]),
    ("187261476", 72.66405, 40.85792, [59]),
    ("430002604", 323.64904, 58.86047, [56]),
    ("431878376", 120.20292, -19.55985, [88]),
]
tasks = [(tic, ra, dec, sec) for tic, ra, dec, secs in T for sec in secs]


def one(task):
    tic, ra, dec, sec = task
    dest = OUT / f"{tic}_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 10000:
        return tic, sec, "exists", dest.stat().st_size
    for attempt in range(4):
        try:
            u = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
            rr = requests.get(u, params={"ra": ra, "dec": dec, "x": 15, "y": 15,
                                         "units": "px", "sector": sec}, timeout=600)
            if rr.status_code != 200 or rr.content[:2] != b"PK":
                raise RuntimeError(f"HTTP {rr.status_code} {rr.text[:200]}")
            z = zipfile.ZipFile(io.BytesIO(rr.content))
            names = [n for n in z.namelist() if n.lower().endswith(".fits")]
            if not names:
                raise RuntimeError("no fits")
            data = z.read(names[0])
            dest.write_bytes(data)
            h = fits.open(io.BytesIO(data))
            d = h[1].data
            return (tic, sec, f"ok n={len(d)} t={np.nanmin(d['TIME']):.1f}-{np.nanmax(d['TIME']):.1f}",
                    dest.stat().st_size)
        except Exception as exc:  # noqa: BLE001
            print("retry", tic, sec, repr(exc)[:160], flush=True)
            time.sleep(4 * (attempt + 1))
    return tic, sec, "FAILED", 0


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, tasks):
            print(res, flush=True)
