"""48-ds2-0: download every TESS light-curve product listed for the two TICs.

Resumable, at most 3 parallel MAST downloads.  Files -> cache/kill_two_tippers/tess/<tic>/.
"""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import sys
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_tippers"
ROOT = OUT / "tess"

def valid(p):
    try:
        if p.stat().st_size < 2000:
            return False
        with open(p, "rb") as h:
            head = h.read(8000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION" in head
    except OSError:
        return False

d = pd.read_csv(OUT / "mast_products.csv", low_memory=False)
d = d[d.is_lc.astype(bool)].copy()
d = d.drop_duplicates("dataURL")
tasks = []
for _, r in d.iterrows():
    fn = str(r.dataURL).split("/")[-1]
    tasks.append((str(r.tic), fn, str(r.dataURL), ROOT / str(r.tic) / fn))
print("tasks", len(tasks), flush=True)

def dl(t):
    tic, fn, uri, dest = t
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return ("skip", tic, fn, "")
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(uri, safe="")
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for a in range(4):
        try:
            with requests.get(url, timeout=(20, 180)) as r:
                r.raise_for_status()
                tmp.write_bytes(r.content)
            if not valid(tmp):
                raise IOError("not FITS")
            tmp.replace(dest)
            return ("done", tic, fn, str(dest.stat().st_size))
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            tmp.unlink(missing_ok=True)
            time.sleep(2 + 3 * a)
    return ("failed", tic, fn, last)

t0 = time.time()
res = []
with cf.ThreadPoolExecutor(max_workers=3) as pool:
    for i, r in enumerate(pool.map(dl, tasks), 1):
        res.append(r)
        print(i, len(tasks), r, round(time.time() - t0, 1), flush=True)
status = pd.DataFrame(res, columns=["status", "tic", "file", "detail"])
status.to_csv(OUT / "tess_download_status.csv", index=False)
print(status.status.value_counts().to_dict())
