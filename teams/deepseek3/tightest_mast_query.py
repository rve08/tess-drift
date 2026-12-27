"""List MAST TESS light-curve products for TIC 376904498 (job 30-ds3-a)."""
import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "tightest"
OUT.mkdir(parents=True, exist_ok=True)
TIC = "376904498"
URL = "https://mast.stsci.edu/api/v0/invoke"

cols = (
    "obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,"
    "dataproduct_type,t_exptime,dataURL"
)
filters = [
    {"paramName": "target_name", "values": [TIC]},
    {"paramName": "dataproduct_type", "values": ["timeseries"]},
]
req = {
    "service": "Mast.Caom.Filtered",
    "format": "json",
    "pagesize": 2000,
    "params": {"columns": cols, "filters": filters},
}
r = requests.post(URL, data={"request": json.dumps(req)}, timeout=180)
print("status", r.status_code, "bytes", len(r.text), flush=True)
j = r.json()
print(j.get("status"), "rows", len(j.get("data", [])), flush=True)
d = pd.DataFrame(j.get("data", []))
d.to_csv(OUT / "mast_products.csv", index=False)
print(d.groupby(["provenance_name", "t_exptime"]).size().to_string(), flush=True)
keep = d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])].copy()
keep["sequence_number"] = pd.to_numeric(keep["sequence_number"], errors="coerce")
print(
    keep.sort_values(["provenance_name", "sequence_number"])[
        ["provenance_name", "sequence_number", "t_exptime", "dataURL"]
    ].to_string(max_rows=200),
    flush=True,
)
