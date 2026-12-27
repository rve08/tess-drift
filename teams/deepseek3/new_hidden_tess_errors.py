"""Re-download the cached TESS light curves to add per-point flux errors."""
from __future__ import annotations

import io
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
sys.path.insert(0, str(TEAM / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
tic = pd.read_csv(CACHE / "tic_info.csv", dtype={"GAIA": str, "ID": str})
COORD = {r.ID: (float(r.ra), float(r.dec)) for _, r in tic.iterrows()}
d = pd.read_csv(CACHE / "tess_products_summary.csv", dtype={"tic": str})
d = d[d.sector < 200].copy()
tasks = []
for (ticid, sec), g in d.groupby(["tic", "sector"]):
    ts = g[g.provenance == "TESS-SPOC"]
    x = (ts.sort_values("exptime").iloc[0] if len(ts) else g.sort_values("exptime").iloc[0])
    tasks.append((ticid, int(sec), x.provenance, x.exptime, x.dataURL))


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
        z = np.load(dest)
        if "e" in z.files:
            return ticid, sec, "has e", prov
    r = get("https://mast.stsci.edu/api/v0.1/Download/file", {"uri": url})
    if r is None or r.status_code != 200 or r.content[:6] != b"SIMPLE":
        return ticid, sec, "FAILED", prov
    try:
        hd = fits.open(io.BytesIO(r.content))[1].data
        names = hd.columns.names
        t = np.asarray(hd["TIME"], float)
        q = np.asarray(hd["QUALITY"]).astype(np.int64)
        if prov == "TESS-SPOC":
            y = np.asarray(hd["PDCSAP_FLUX"], float)
            e = np.asarray(hd["PDCSAP_FLUX_ERR"], float)
            mq = q == 0
        else:
            fc = None
            for cand in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                if cand in names:
                    fc = cand
                    break
            y = np.asarray(hd[fc], float)
            ec = fc + "_ERR"
            e = np.asarray(hd[ec], float) if ec in names else np.full(len(y), np.nan)
            mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            if sec in BAD:
                cad = np.asarray(hd["CADENCENO"], float)
                ra, dec = COORD[ticid]
                t = np.asarray(true_time(sec, cad, ra, dec), float)
        good = mq & np.isfinite(t) & np.isfinite(y) & (y > 0)
        if good.sum() < 100:
            return ticid, sec, f"too few {int(good.sum())}", prov
        med = float(np.median(y[good]))
        ee = e[good] / med
        ee = np.where(np.isfinite(ee) & (ee > 0), ee, np.nanmedian(ee[np.isfinite(ee) & (ee > 0)]) if np.any(np.isfinite(ee) & (ee > 0)) else 1e-4)
        np.savez(dest, t=t[good], f=y[good].astype(float), e=np.asarray(ee, float),
                 provenance=prov, exptime=exptime, med=med)
        return ticid, sec, f"ok {int(good.sum())}", prov
    except Exception as ex:
        return ticid, sec, f"parsefail {repr(ex)[:100]}", prov


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(one, tasks):
            print(res, flush=True)
