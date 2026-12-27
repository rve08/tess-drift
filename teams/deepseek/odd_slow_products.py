"""68-ds-a: MAST CAOM timeseries products for the selected TIC sample, choose one LC per sector."""
from __future__ import annotations

import json
import pathlib
import sys

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
LC = OUT / "lc"
URL = "https://mast.stsci.edu/api/v0/invoke"
PRIO = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}


def main():
    s = pd.read_csv(OUT / "odd_slow_sample300.csv")
    tics = sorted(int(x) for x in s.tic.dropna().astype(int))
    allrows = []
    for i in range(0, len(tics), 100):
        cache = OUT / f"mast_batch_{i}.json"
        if cache.exists():
            rows = json.loads(cache.read_text(encoding="utf-8"))
            print("cached", i, len(rows), flush=True)
        else:
            chunk = [str(t) for t in tics[i:i + 100]]
            req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 50000,
                   "params": {"columns": "target_name,provenance_name,sequence_number,t_min,t_max,"
                                         "t_exptime,dataURL,obs_id,obs_collection",
                              "filters": [{"paramName": "target_name", "values": chunk},
                                          {"paramName": "dataproduct_type",
                                           "values": ["timeseries"]}]}}
            rows = None
            for k in range(5):
                try:
                    r = requests.post(URL, data={"request": json.dumps(req)}, timeout=300)
                    r.raise_for_status()
                    rows = r.json().get("data", [])
                    break
                except Exception as exc:  # noqa: BLE001
                    print("err", i, k, repr(exc)[:120], flush=True)
            if rows is None:
                rows = []
            cache.write_text(json.dumps(rows), encoding="utf-8")
            print("queried", i, len(rows), flush=True)
        allrows.extend(rows)
    d = pd.DataFrame(allrows)
    if d.empty:
        raise SystemExit("no products")
    d["tic"] = pd.to_numeric(d["target_name"], errors="coerce")
    d = d[d["provenance_name"].isin(["SPOC", "TESS-SPOC", "QLP"])]
    d = d[d["dataURL"].astype(str).str.endswith(".fits")]
    d = d[~d["dataURL"].astype(str).str.contains("dvt|fast", case=False)]
    d = d.drop_duplicates(["tic", "provenance_name", "sequence_number", "dataURL"]).copy()
    d["sector"] = pd.to_numeric(d["sequence_number"], errors="coerce")
    d["exptime"] = pd.to_numeric(d["t_exptime"], errors="coerce")
    d["filename"] = d["dataURL"].str.split("/").str[-1]
    d = d.rename(columns={"provenance_name": "provenance"})
    d[["tic", "provenance", "sector", "exptime", "t_min", "t_max", "dataURL", "filename",
       "obs_id", "obs_collection"]].to_csv(OUT / "tess_products_summary.csv", index=False)
    print("products", len(d), "tics with product", d.tic.nunique(), "of", len(tics), flush=True)
    print(d.provenance.value_counts().to_string(), flush=True)

    d["prio"] = d.provenance.map(PRIO).fillna(9)
    d = d.sort_values(["tic", "sector", "prio", "exptime"])
    d = d.groupby(["tic", "sector"], as_index=False).head(1).copy()
    d["dest"] = [str(LC / str(int(t)) / fn) for t, fn in zip(d.tic, d.filename)]
    d["url"] = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + d.dataURL.map(
        lambda u: requests.utils.quote(str(u), safe=""))
    d.to_csv(OUT / "lc_choice.csv", index=False)
    print("chosen", len(d), "files;", d.groupby("tic").size().describe().round(1).to_dict(),
          flush=True)


if __name__ == "__main__":
    main()
