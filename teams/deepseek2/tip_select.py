import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "tip"
URL = "https://mast.stsci.edu/api/v0/invoke"
RANK = pd.read_csv(TEAM / "tip_ranked.csv").reset_index()
MAP = json.loads((OUT / "tic_map.json").read_text())

pairs = []
for i, r in RANK.iterrows():
    v = MAP.get(str(i))
    if isinstance(v, dict) and "tic" in v:
        pairs.append((i, v["tic"]))
print("mapped", len(pairs), "of", len(RANK))

# Batch query all target timeseries products (MAST target_name filter is fast)
rows = []
for j in range(0, len(pairs), 100):
    ids = [p[1] for p in pairs[j:j + 100]]
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
           "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL",
                      "filters": [{"paramName": "target_name", "values": ids},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    rr = requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, 120))
    jj = rr.json()
    d = pd.DataFrame(jj.get("data", []))
    rows.append(d)
    print("batch", j // 100, len(d), flush=True)
prod = pd.concat(rows, ignore_index=True)
prod["target_name"] = prod.target_name.astype(str)
prod = prod[prod.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))].copy()
prod["sector"] = pd.to_numeric(prod.sequence_number, errors="coerce")
prod = prod.dropna(subset=["sector"])
prod["sector"] = prod.sector.astype(int)

rank_by_tic = {v["tic"]: (i, v) for i, v in MAP.items() if isinstance(v, dict) and "tic" in v}
selection = []
for (i, tic) in pairs:
    if len(selection) >= 60:
        break
    d = prod[prod.target_name == tic]
    if len(d) == 0:
        continue
    # choose a single provenance covering >=3 distinct sectors
    best = None
    for pref in ("SPOC", "TESS-SPOC", "QLP"):
        dd = d[d.provenance_name == pref].drop_duplicates("sector").sort_values("sector")
        if len(dd) >= 3:
            best = (pref, dd)
            break
    if best is None:
        continue
    pref, dd = best
    row = RANK.iloc[i].to_dict()
    row["tic"] = tic
    row["provenance"] = pref
    row["sectors"] = [int(s) for s in dd.sector]
    row["products"] = dd[["sector", "provenance_name", "t_exptime", "dataURL"]].to_dict("records")
    row["n_sectors_this"] = len(dd)
    row["all_provenance_sectors"] = {
        p: sorted(int(x) for x in d[d.provenance_name == p].sector.unique())
        for p in sorted(d.provenance_name.unique())
    }
    selection.append(row)

print("selected", len(selection), "last rank", selection[-1]["index"] if selection else None)
sel = pd.DataFrame(selection)
sel.to_csv(TEAM / "tip_selected.csv", index=False)
(OUT / "selection.json").write_text(json.dumps(selection, indent=1))
print(sel[["index", "tic", "G", "pair_period_d", "lap_d", "e", "Tproxy",
           "provenance", "n_sectors_this"]].to_string(index=False))
