"""58-ds2-a: download all TESS light-curve products for the three TICs (resumable)."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses"
ROOT = OUT / "tess"
TICS = ["421256472", "270848701", "353151196"]


def valid(p):
    try:
        if p.stat().st_size < 10000:
            return False
        with open(p, "rb") as h:
            head = h.read(12000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION" in head
    except OSError:
        return False


tasks = []
for tic in TICS:
    d = pd.read_csv(OUT / f"mast_products_{tic}.csv", dtype={"target_name": str})
    d = d[d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))].copy()
    for _, r in d.iterrows():
        fn = str(r.dataURL).split("/")[-1]
        dest = ROOT / tic / fn
        tasks.append((tic, str(r.provenance_name), int(r.sequence_number), str(r.dataURL), dest))

print("tasks", len(tasks), flush=True)


def dl(t):
    tic, prov, sec, uri, dest = t
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip", tic, prov, sec, ""
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(uri, safe="")
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for attempt in range(4):
        try:
            with requests.get(url, timeout=(20, 240), stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as h:
                    for ch in r.iter_content(1 << 20):
                        if ch:
                            h.write(ch)
            if not valid(tmp):
                raise IOError("not FITS")
            tmp.replace(dest)
            return "done", tic, prov, sec, str(dest.stat().st_size)
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
            tmp.unlink(missing_ok=True)
            time.sleep(2 * (attempt + 1))
    return "failed", tic, prov, sec, last


t0 = time.time()
with cf.ThreadPoolExecutor(max_workers=4) as pool:
    for i, x in enumerate(pool.map(dl, tasks), 1):
        print(i, len(tasks), x, round(time.time() - t0, 1), flush=True)
