"""Download the TESS sector-70 light curves of TIC 376904498 (job 30-ds3-a)."""
import pathlib
import time
import urllib.parse

import pandas as pd
import requests
from astropy.io import fits
import io
import numpy as np

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "tightest" / "tess"
OUT.mkdir(parents=True, exist_ok=True)
d = pd.read_csv(TEAM / "cache" / "tightest" / "mast_products.csv")
d = d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])].copy()

for _, r in d.iterrows():
    prov = r["provenance_name"]
    dest = OUT / f"{prov}_s{int(r['sequence_number']):04d}.fits"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", dest.name, dest.stat().st_size, flush=True)
        continue
    uri = r["dataURL"]
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(uri, safe="")
    last = None
    for attempt in range(5):
        try:
            rr = requests.get(url, timeout=180)
            print(prov, "s", r["sequence_number"], rr.status_code, len(rr.content), rr.content[:6], flush=True)
            if rr.ok and rr.content[:6] == b"SIMPLE":
                dest.write_bytes(rr.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True)
                break
            last = f"HTTP {rr.status_code} {rr.content[:100]!r}"
        except Exception as exc:
            last = repr(exc)[:200]
        time.sleep(3 * (attempt + 1))
    else:
        print("FAILED", prov, last, flush=True)

for f in sorted(OUT.glob("*.fits")):
    hdul = fits.open(f)
    print("\n==", f.name, "extensions", len(hdul))
    h = hdul[1].header
    print("EXTNAME", h.get("EXTNAME"), "TUNIT1", h.get("TUNIT1"), "columns:", hdul[1].columns.names)
    data = hdul[1].data
    t = np.asarray(data["TIME"], float)
    q = np.asarray(data["QUALITY"])
    print("n", len(t), "time", np.nanmin(t), np.nanmax(t), "quality zero", int((q == 0).sum()))
    for col in hdul[1].columns.names:
        if "FLUX" in col and ("ERR" not in col):
            y = np.asarray(data[col], float)
            print(col, "finite", int(np.isfinite(y).sum()), "median", np.nanmedian(y))
    print("header keys with TIC:", [k for k in h.keys() if "TIC" in k][:10])
