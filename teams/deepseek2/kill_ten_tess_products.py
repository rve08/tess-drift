"""Query MAST for TESS time-series products for the 11 kill-ten TICs."""
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_ten"
T = "https://mast.stsci.edu/api/v0/invoke"
TICS = ["51172131", "272082148", "263306118", "450338244", "63219967",
        "383190695", "419472072", "24077360", "288549085", "243569925", "26271720"]

for tic in TICS:
    dest = OUT / f"tess_{tic}_products.csv"
    if dest.exists() and dest.stat().st_size > 100:
        print(tic, "cached", dest.stat().st_size, flush=True)
        continue
    filters = [{"paramName": "target_name", "values": [tic]},
               {"paramName": "dataproduct_type", "values": ["timeseries"]}]
    cols = ("obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,"
            "dataproduct_type,t_exptime,dataURL")
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
           "params": {"columns": cols, "filters": filters}}
    try:
        r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
        d = pd.DataFrame(r.json().get("data", [])) if r.status_code == 200 else pd.DataFrame()
    except Exception as e:
        print(tic, "ERR", repr(e)[:200], flush=True)
        continue
    d.to_csv(dest, index=False)
    if len(d):
        g = d.groupby(["provenance_name", "t_exptime"]).size().to_dict()
        print(tic, "rows", len(d), g, flush=True)
    else:
        print(tic, "rows 0 status", r.status_code, flush=True)
    time.sleep(1)
