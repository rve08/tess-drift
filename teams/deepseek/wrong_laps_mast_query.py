"""65-ds-a: MAST CAOM timeseries products for the sample TICs, in multi-target batches."""
from __future__ import annotations

import io
import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
URL = "https://mast.stsci.edu/api/v0/invoke"


def main():
    s = pd.read_csv(OUT / "samples_with_tics.csv")
    tics = sorted(int(x) for x in s.tic.dropna().astype(int))
    allrows = []
    for i in range(0, len(tics), 100):
        chunk = [str(t) for t in tics[i:i + 100]]
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 50000,
               "params": {"columns": "target_name,provenance_name,sequence_number,t_min,t_max,t_exptime,"
                                     "dataURL,obs_id,obs_collection",
                          "filters": [{"paramName": "target_name", "values": chunk},
                                      {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
        for k in range(4):
            try:
                r = requests.post(URL, data={"request": json.dumps(req)}, timeout=300)
                r.raise_for_status()
                j = r.json()
                rows = j.get("data", [])
                print(i, len(rows), flush=True)
                allrows.extend(rows)
                break
            except Exception as exc:  # noqa: BLE001
                print("err", i, k, repr(exc)[:100], flush=True)
        (OUT / f"mast_batch_{i}.json").write_text(json.dumps(allrows), encoding="utf-8")

    d = pd.DataFrame(allrows)
    d["tic"] = pd.to_numeric(d["target_name"], errors="coerce")
    d = d[d["provenance_name"].isin(["SPOC", "TESS-SPOC", "QLP"])]
    d = d[d["dataURL"].astype(str).str.endswith(".fits")]
    d = d[~d["dataURL"].astype(str).str.contains("dvt|fast", case=False)]
    d = d.drop_duplicates(["tic", "provenance_name", "sequence_number", "dataURL"]).copy()
    d["sector"] = d["sequence_number"].astype(int)
    d["exptime"] = pd.to_numeric(d["t_exptime"], errors="coerce")
    d["filename"] = d["dataURL"].str.split("/").str[-1]
    d = d.rename(columns={"provenance_name": "provenance"})
    d[["tic", "provenance", "sector", "exptime", "t_min", "t_max", "dataURL", "filename",
       "obs_id", "obs_collection"]].to_csv(OUT / "tess_products_summary.csv", index=False)
    print("products", len(d), "tics", d.tic.nunique(), "of", len(tics))
    print(d.provenance.value_counts().to_string())
    m = s.merge(d.groupby("tic").size().rename("nprod"), left_on="tic", right_index=True, how="left")
    print(m.groupby("group").nprod.describe().round(1).to_string())
    print("tics with no product:", int(m.nprod.isna().sum()))
    print(d.groupby("provenance").exptime.describe().round(0).to_string())


if __name__ == "__main__":
    main()
