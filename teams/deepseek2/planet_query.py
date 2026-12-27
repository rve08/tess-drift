"""List MAST TESS light-curve products for the six planet-claim stars (read only)."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"
OUT.mkdir(parents=True, exist_ok=True)

TICS = [253270207, 457579488, 123951716, 82893635, 139699256, 158330804]


def caom_query(tic):
    url = "https://mast.stsci.edu/api/v0/invoke"
    filters = [
        {"paramName": "target_name", "values": [str(tic)]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
    ]
    cols = (
        "obs_id,obs_collection,target_name,sequence_number,provenance_name,"
        "s_ra,s_dec,dataproduct_type,t_exptime,dataURL,obsid"
    )
    req = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "pagesize": 5000,
        "page": 1,
        "params": {"columns": cols, "filters": filters},
    }
    last = None
    for attempt in range(5):
        try:
            r = requests.post(url, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            return pd.DataFrame(r.json()["data"])
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:200]
            print("retry", tic, last, flush=True)
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"CAOM query failed for {tic}: {last}")


def main():
    frames = []
    for tic in TICS:
        df = caom_query(tic)
        df["tic"] = tic
        print(tic, len(df), flush=True)
        if len(df):
            print(df.groupby(["provenance_name", "t_exptime"]).size().to_string(), flush=True)
        frames.append(df)
        time.sleep(1)
    allp = pd.concat(frames, ignore_index=True)
    allp.to_csv(OUT / "mast_products_all.csv", index=False)
    print("total", len(allp))
    print(allp.groupby(["tic", "provenance_name"]).size().to_string())


if __name__ == "__main__":
    main()
