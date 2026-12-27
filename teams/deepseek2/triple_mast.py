"""58-ds2-a: list MAST timeseries products for the three TICs."""
from __future__ import annotations

import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses"
T = "https://mast.stsci.edu/api/v0/invoke"
TICS = ["421256472", "270848701", "353151196"]

for tic in TICS:
    filters = [{"paramName": "target_name", "values": [tic]},
               {"paramName": "dataproduct_type", "values": ["timeseries"]}]
    cols = ("obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,"
            "dataproduct_type,t_exptime,dataURL,project")
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
           "params": {"columns": cols, "filters": filters}}
    r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
    d = pd.DataFrame(r.json().get("data", [])) if r.status_code == 200 else pd.DataFrame()
    print("\n===", tic, "status", r.status_code, "rows", len(d))
    if len(d):
        print(d.groupby(["provenance_name", "t_exptime"]).size().to_string())
        print(d[["provenance_name", "sequence_number", "t_exptime", "dataURL"]]
              .sort_values(["provenance_name", "sequence_number"]).to_string(max_rows=300))
    d.to_csv(OUT / f"mast_products_{tic}.csv", index=False)
