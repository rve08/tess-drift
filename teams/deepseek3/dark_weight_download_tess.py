"""Download one light curve per TESS sector for TIC 276984693."""
from __future__ import annotations

import io
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dark_weight" / "tess"
OUT.mkdir(parents=True, exist_ok=True)
d = pd.read_csv(TEAM / "cache" / "dark_weight" / "tess_products_summary.csv")


def pick():
    tasks = []
    for sec, g in d.groupby("sector"):
        sp = g[g.provenance == "TESS-SPOC"]
        x = sp.sort_values("exptime").iloc[0] if len(sp) else g.sort_values("exptime").iloc[0]
        tasks.append((int(sec), x.provenance, float(x.exptime), x.dataURL))
    return tasks


def one(task):
    sec, prov, exptime, url = task
    dest = OUT / f"{sec}.npz"
    if dest.exists():
        return sec, "exists"
    for attempt in range(4):
        try:
            r = requests.get("https://mast.stsci.edu/api/v0.1/Download/file", params={"uri": url}, timeout=180)
            if r.status_code != 200 or r.content[:6] != b"SIMPLE":
                raise IOError(f"HTTP {r.status_code}, {r.content[:20]!r}")
            h = fits.open(io.BytesIO(r.content))[1].data
            t = np.asarray(h["TIME"], float)
            if prov == "TESS-SPOC":
                y = np.asarray(h["PDCSAP_FLUX"], float)
            else:
                y = np.asarray(h["SAP_FLUX"], float)
            q = np.asarray(h["QUALITY"])
            if prov == "TESS-SPOC":
                mq = q == 0
            else:
                mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            good = mq & np.isfinite(t) & np.isfinite(y)
            if good.sum() < 100:
                return sec, f"too few {good.sum()}"
            np.savez(dest, t=t[good], f=y[good], provenance=prov, exptime=exptime)
            return sec, f"ok {good.sum()} {prov} {exptime}"
        except Exception as exc:
            err = repr(exc)[:150]
            time.sleep(3 * (attempt + 1))
    return sec, "FAILED " + err


if __name__ == "__main__":
    tasks = pick()
    print("tasks", len(tasks), flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, tasks):
            print(res, flush=True)
