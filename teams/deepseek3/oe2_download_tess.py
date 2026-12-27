"""57-ds3-b: download one best TESS light curve per sector for the 11 scan-angle stars."""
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
CACHE = TEAM / "cache" / "odd_eclipses" / "scanangle"
OUT = CACHE / "tess"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(TEAM / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
tics = pd.read_csv(TEAM / "cache" / "odd_eclipses" / "scanangle_sample.csv", dtype={"tic": str, "source_id": str})
COORD = {str(r.tic): (float(r.ra), float(r.dec)) for _, r in tics.iterrows() if pd.notna(r.tic)}
d = pd.read_csv(CACHE / "tess_products.csv", dtype={"tic": str})
d = d[d.sector < 200].copy()
PRI = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}
tasks = []
for (ticid, sec), g in d.groupby(["tic", "sector"]):
    g = g.copy()
    g["pri"] = g.provenance.map(PRI)
    x = g.sort_values(["pri", "exptime"]).iloc[0]
    tasks.append((ticid, int(sec), x.provenance, float(x.exptime), x.dataURL))


def get(url, params, n=4):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=180)
            if r.status_code == 200 or r.status_code == 404:
                return r
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2 + 3 * i)
    return None


def one(task):
    ticid, sec, prov, exptime, url = task
    dest = OUT / f"{ticid}_{sec}.npz"
    if dest.exists():
        try:
            z = np.load(dest)
            if "e" in z.files:
                return ticid, sec, "exists", prov
        except Exception:  # noqa: BLE001
            pass
    r = get("https://mast.stsci.edu/api/v0.1/Download/file", {"uri": url})
    if r is None or r.status_code != 200 or r.content[:6] != b"SIMPLE":
        return ticid, sec, f"FAILED {None if r is None else r.status_code}", prov
    try:
        hd = fits.open(io.BytesIO(r.content))[1].data
        names = hd.columns.names
        t = np.asarray(hd["TIME"], float)
        q = np.asarray(hd["QUALITY"]).astype(np.int64)
        if prov in ("SPOC", "TESS-SPOC"):
            f = np.asarray(hd["PDCSAP_FLUX"], float)
            e = np.asarray(hd["PDCSAP_FLUX_ERR"], float)
            mq = q == 0
        else:
            fc = None
            for cand in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                if cand in names:
                    fc = cand
                    break
            f = np.asarray(hd[fc], float)
            ec = fc + "_ERR"
            e = np.asarray(hd[ec], float) if ec in names else np.full(len(f), np.nan)
            mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            if sec in BAD:
                cad = np.asarray(hd["CADENCENO"], float)
                ra, dec = COORD[ticid]
                t = np.asarray(true_time(sec, cad, ra, dec), float)
        good = mq & np.isfinite(t) & np.isfinite(f) & (f > 0)
        if good.sum() < 200:
            return ticid, sec, f"too few {int(good.sum())}", prov
        np.savez(dest, t=t[good], f=f[good].astype(float), e=e[good].astype(float),
                 provenance=prov, exptime=exptime)
        return ticid, sec, f"ok {int(good.sum())}", prov
    except Exception as ex:  # noqa: BLE001
        return ticid, sec, f"parsefail {repr(ex)[:100]}", prov


if __name__ == "__main__":
    print("tasks", len(tasks), flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(one, tasks):
            print(res, flush=True)
    print("files", len(list(OUT.glob("*.npz"))), flush=True)
