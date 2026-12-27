"""Find and summarize TESS light-curve products for TIC 276984693."""
from __future__ import annotations

import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dark_weight"
OUT.mkdir(parents=True, exist_ok=True)
TIC = "276984693"
URL = "https://mast.stsci.edu/api/v0/invoke"
req = {
    "service": "Mast.Caom.Filtered", "format": "json", "pagesize": 2000,
    "params": {
        "columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection",
        "filters": [
            {"paramName": "target_name", "values": [TIC]},
            {"paramName": "dataproduct_type", "values": ["timeseries"]},
        ],
    },
}
r = requests.post(URL, data={"request": json.dumps(req)}, timeout=180)
r.raise_for_status()
j = r.json()
(OUT / "tess_products.json").write_text(json.dumps(j), encoding="utf-8")
rows = []
for x in j.get("data", []):
    u = str(x.get("dataURL", ""))
    if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits") and "dvt" not in u and "fast" not in u:
        rows.append(dict(provenance=x.get("provenance_name"), sector=int(x["sequence_number"]),
                         exptime=float(x.get("t_exptime") or 0), tmin=float(x.get("t_min") or 0),
                         tmax=float(x.get("t_max") or 0), dataURL=u,
                         filename=u.split("/")[-1], obs_id=x.get("obs_id")))
d = pd.DataFrame(rows)
d.to_csv(OUT / "tess_products_summary.csv", index=False)
print("products", len(d), flush=True)
print(d.groupby(["provenance", "sector"]).size().to_string(), flush=True)
