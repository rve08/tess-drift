"""76-ds-a: MAST CAOM timeseries products for the 130 sample TICs (all sectors)."""
from __future__ import annotations

import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "repeat_gaia"
URL = "https://mast.stsci.edu/api/v0/invoke"


def main():
    m = pd.read_csv(OUT / "sample_with_tics.csv")
    tics = sorted(int(x) for x in m.tic.dropna().astype(int))
    allrows = []
    for i in range(0, len(tics), 50):
        chunk = [str(t) for t in tics[i:i + 50]]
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
                if not rows and k < 3:
                    raise RuntimeError("empty transient response")
                allrows.extend(rows)
                break
            except Exception as exc:  # noqa: BLE001
                print("err", i, k, repr(exc)[:100], flush=True)
        (OUT / f"mast_batch_{i}.json").write_text(json.dumps(allrows), encoding="utf-8")

    d = pd.DataFrame(allrows)
    print("raw rows", len(d), flush=True)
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
    print("products", len(d), "tics", d.tic.nunique(), "of", len(tics), flush=True)
    print(d.provenance.value_counts().to_string(), flush=True)
    cnt = d.groupby("tic").size()
    m["nprod"] = m.tic.map(cnt).fillna(0).astype(int)
    print("tics with no product:", int((m.nprod == 0).sum()), flush=True)
    print(m[m.nprod == 0][["source_id", "group", "tic"]].to_string())


if __name__ == "__main__":
    main()
