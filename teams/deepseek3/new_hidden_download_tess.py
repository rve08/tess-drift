"""Download the best TESS light curve per sector for the eight targets.

Prefer TESS-SPOC PDCSAP; if a sector has only QLP use QLP SAP (with the
documented QLP clock repair for the bad sectors).  Saves t (BTJD) and flux.
"""
from __future__ import annotations

import io
import os
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
OUT = CACHE / "tess"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(TEAM / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
tic = pd.read_csv(CACHE / "tic_info.csv", dtype={"GAIA": str, "ID": str})
COORD = {r.ID: (float(r.ra), float(r.dec)) for _, r in tic.iterrows()}
d = pd.read_csv(CACHE / "tess_products_summary.csv", dtype={"tic": str})
d = d[d.sector < 200].copy()


def pick():
    tasks = []
    for (ticid, sec), g in d.groupby(["tic", "sector"]):
        ts = g[g.provenance == "TESS-SPOC"]
        if len(ts):
            x = ts.sort_values("exptime").iloc[0]
        else:
            x = g.sort_values("exptime").iloc[0]
        tasks.append((ticid, int(sec), x.provenance, x.exptime, x.dataURL))
    return tasks


def get(url, params, n=4):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=180)
            if r.status_code == 200 or r.status_code == 404:
                return r
        except Exception:
            pass
        time.sleep(2 + 3 * i)
    return None


def one(task):
    ticid, sec, prov, exptime, url = task
    dest = OUT / f"{ticid}_{sec}.npz"
    if dest.exists():
        return ticid, sec, "exists", prov
    r = get("https://mast.stsci.edu/api/v0.1/Download/file", {"uri": url})
    if r is None or r.status_code != 200 or r.content[:6] != b"SIMPLE":
        return ticid, sec, f"FAILED {None if r is None else r.status_code}", prov
    try:
        hd = fits.open(io.BytesIO(r.content))[1].data
        t = np.asarray(hd["TIME"], float)
        if prov == "TESS-SPOC":
            y = np.asarray(hd["PDCSAP_FLUX"], float)
            q = np.asarray(hd["QUALITY"])
            mq = q == 0
        else:
            y = np.asarray(hd["SAP_FLUX"], float)
            q = np.asarray(hd["QUALITY"])
            mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            if sec in BAD:
                cad = np.asarray(hd["CADENCENO"], float)
                ra, dec = COORD[ticid]
                t = np.asarray(true_time(sec, cad, ra, dec), float)
        good = mq & np.isfinite(t) & np.isfinite(y)
        if good.sum() < 100:
            return ticid, sec, f"too few {int(good.sum())}", prov
        np.savez(dest, t=t[good], f=y[good].astype(float), provenance=prov,
                 exptime=exptime)
        return ticid, sec, f"ok {int(good.sum())}", prov
    except Exception as e:
        return ticid, sec, f"parsefail {repr(e)[:80]}", prov


if __name__ == "__main__":
    tasks = pick()
    print("tasks", len(tasks), flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(one, tasks):
            print(res, flush=True)
    print("files", len(list(OUT.glob("*.npz"))))
