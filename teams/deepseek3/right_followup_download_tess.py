"""51-ds3-a follow-up: download one best TESS light curve per sector for the
five best right-measure candidates.  Writes only under teams/deepseek3/cache.
"""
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
D = TEAM / "cache" / "right_measure_194" / "followup"
tics = pd.read_csv(D / "top5_tic.csv")


def tasks():
    T = []
    for _, r in tics.iterrows():
        tic = str(int(r["ID"]))
        p = D / f"tess_products_{tic}.csv"
        if p.stat().st_size < 10:
            continue
        d = pd.read_csv(p)
        if not len(d):
            continue
        for sec, g in d.groupby("sector"):
            # shortest cadence first, then SPOC/TESS-SPOC ahead of QLP
            pref = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}
            g = g.assign(pref=g.provenance.map(pref)).sort_values(["exptime", "pref"]).iloc[0]
            T.append((tic, int(sec), g.provenance, float(g.exptime), g.dataURL))
    return T


def one(task):
    tic, sec, prov, exptime, url = task
    out = D / f"tess_{tic}"
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"{sec}.npz"
    if dest.exists():
        return tic, sec, "exists"
    err = "?"
    for attempt in range(4):
        try:
            r = requests.get("https://mast.stsci.edu/api/v0.1/Download/file",
                             params={"uri": url}, timeout=240)
            if r.status_code != 200 or r.content[:6] != b"SIMPLE":
                raise IOError(f"HTTP {r.status_code}, {r.content[:20]!r}")
            h = fits.open(io.BytesIO(r.content))[1].data
            t = np.asarray(h["TIME"], float)
            if prov in ("SPOC", "TESS-SPOC"):
                y = np.asarray(h["PDCSAP_FLUX"], float)
                q = np.asarray(h["QUALITY"])
                mq = q == 0
            else:
                # QLP: prefer SAP_FLUX; quality bit mask as in dimtwo_download_tess
                if "SAP_FLUX" in h.names:
                    y = np.asarray(h["SAP_FLUX"], float)
                else:
                    y = np.asarray(h["PDCSAP_FLUX"], float)
                q = np.asarray(h["QUALITY"]) if "QUALITY" in h.names else np.zeros(len(t))
                mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            good = mq & np.isfinite(t) & np.isfinite(y)
            if good.sum() < 50:
                return tic, sec, f"too few {good.sum()}"
            np.savez(dest, t=t[good], f=y[good], provenance=prov, exptime=exptime)
            return tic, sec, f"ok {good.sum()} {prov} {exptime}"
        except Exception as exc:
            err = repr(exc)[:150]
            time.sleep(3 * (attempt + 1))
    return tic, sec, "FAILED " + err


if __name__ == "__main__":
    T = tasks()
    print("tasks", len(T), flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, T):
            print(res, flush=True)
