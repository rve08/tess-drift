"""62-ds-a: download the five pipeline light curves only as cross-check."""
from __future__ import annotations

import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
PIPE = OUT / "pipeline"
PIPE.mkdir(exist_ok=True)
TIC = "353151196"
T = "https://mast.stsci.edu/api/v0/invoke"

req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
       "params": {"columns": "obs_id,provenance_name,sequence_number,t_exptime,dataURL",
                  "filters": [{"paramName": "target_name", "values": [TIC]},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
d = pd.DataFrame(r.json().get("data", []))
d = d[d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))].copy()
d.to_csv(OUT / "mast_light_products.csv", index=False)
print(d.groupby(["provenance_name"]).size())
for _, row in d.iterrows():
    fn = str(row.dataURL).split("/")[-1]
    dest = PIPE / fn
    if dest.exists() and dest.stat().st_size > 10000:
        print("cached", fn)
        continue
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(str(row.dataURL), safe="")
    try:
        rr = requests.get(url, timeout=(30, 300))
        if rr.status_code == 200 and rr.content[:7] == b"SIMPLE ":
            dest.write_bytes(rr.content)
            print("done", fn, len(rr.content))
        else:
            print("FAIL", fn, rr.status_code, len(rr.content), rr.content[:40])
    except Exception as e:  # noqa: BLE001
        print("ERR", fn, repr(e)[:200])
