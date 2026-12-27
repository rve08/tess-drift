"""MAST product list for the 45 subset stars that have TESS events."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd"
OUT.mkdir(parents=True, exist_ok=True)

L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
E = pd.read_csv(TEAM.parent / "claude" / "shared" / "check_long_eclipses_events.csv",
                dtype={"g": str, "tic": str})
E["g"] = E["g"].astype(str)
E["tic_s"] = E["tic"].fillna("").str.replace(".0", "", regex=False)
WEIGHED = {"394277090", "357031563", "287996698", "283270571", "196433833",
           "143149326", "9825807", "283027405", "107947020", "100527598", "400590337"}
sub = L[~L["tic_s"].isin(WEIGHED)]
subg = set(sub["gaia_dr4"].astype(str))
ev = E[E["g"].isin(subg) & E["sector"].notna()].copy()
tics = sorted(ev["tic_s"].unique())
print("TICs", len(tics), "events", len(ev), flush=True)

req = {
    "service": "Mast.Caom.Filtered", "format": "json", "pagesize": 30000,
    "params": {
        "columns": "obs_id,target_name,sequence_number,provenance_name,t_exptime,dataURL,t_min,t_max",
        "filters": [
            {"paramName": "target_name", "values": tics},
            {"paramName": "dataproduct_type", "values": ["timeseries"]},
        ],
    },
}
r = requests.post("https://mast.stsci.edu/api/v0/invoke",
                  data={"request": json.dumps(req)}, timeout=300)
print(r.status_code, len(r.text), flush=True)
d = pd.DataFrame(r.json()["data"])
d.to_csv(OUT / "mast_products.csv", index=False)
print(d.groupby("provenance_name").size().to_string(), flush=True)
print("rows", len(d), "unique (tic,sector)",
      d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])]
      [["target_name", "sequence_number"]].drop_duplicates().shape[0], flush=True)
print(d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])]
      .groupby(["provenance_name", "t_exptime"]).size().to_string(), flush=True)
