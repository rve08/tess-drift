"""57-ds3-a: download the archived TESS HLSP light curves found by oe_query.py."""
from __future__ import annotations

import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
OUT = D / "lc"
OUT.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(D / "tess_products_all.csv")


def one(row):
    prov = str(row.provenance).strip()
    sec = int(row.sector)
    dest = OUT / f"{prov}_{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 10000:
        return prov, sec, "exists"
    url = str(row.dataURL)
    err = "?"
    for attempt in range(4):
        try:
            r = requests.get("https://mast.stsci.edu/api/v0.1/Download/file",
                             params={"uri": url}, timeout=240)
            ok = r.status_code == 200 and r.content[:6] == b"SIMPLE"
            print(prov, sec, "HTTP", r.status_code, len(r.content), r.content[:14], flush=True)
            if not ok:
                raise IOError(f"HTTP {r.status_code}, {r.content[:30]!r}")
            dest.write_bytes(r.content)
            h = fits.open(dest)
            return prov, sec, f"ok ext1={list(h[1].columns.names)}"
        except Exception as exc:  # noqa: BLE001
            err = repr(exc)[:160]
            time.sleep(3 * (attempt + 1))
    return prov, sec, "FAILED " + err


if __name__ == "__main__":
    rows = [r for _, r in df.iterrows()]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, rows):
            print("RESULT", res, flush=True)
