"""51-ds3-b: download one TESS light curve per sector for the four tipper targets."""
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
D = TEAM / "cache" / "kill_four_tippers"
OUT = D / "tess"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(TEAM / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
PRI = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}
tic = pd.read_csv(D / "tic_info.csv", dtype={"ID": str})
COORD = {r.ID: (float(r.ra), float(r.dec)) for _, r in tic.iterrows()}
TICS = list(COORD)


def tasks():
    T = []
    for ticid in TICS:
        d = pd.read_csv(D / f"tess_products_{ticid}.csv")
        for sec, g in d.groupby("sector"):
            g = g.assign(pref=g.provenance.map(PRI)).sort_values(["exptime", "pref"])
            x = g.iloc[0]
            T.append((ticid, int(sec), x.provenance, float(x.exptime), x.dataURL))
    return T


def get(url, params, n=4):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=240)
            if r.status_code == 200:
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
            return ticid, sec, "exists", prov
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
        return ticid, sec, f"ok {int(good.sum())} {prov} {exptime}", prov
    except Exception as ex:
        return ticid, sec, f"parsefail {repr(ex)[:120]}", prov


if __name__ == "__main__":
    T = tasks()
    print("tasks", len(T), flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, T):
            print(res, flush=True)
