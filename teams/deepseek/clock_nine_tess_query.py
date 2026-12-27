"""Query MAST CAOM timeseries products for the nine clock targets."""
from __future__ import annotations
import concurrent.futures as cf
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "clock_nine"
CACHE.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"


def query(tic):
    req = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "pagesize": 2000,
        "params": {
            "columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection",
            "filters": [
                {"paramName": "target_name", "values": [str(tic)]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
            ],
        },
    }
    last = None
    for k in range(4):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            j = r.json()
            (CACHE / f"products_{tic}.json").write_text(json.dumps(j), encoding="utf-8")
            return tic, len(j.get("data", [])), None
        except Exception as e:
            last = e
            time.sleep(3 * (k + 1))
    return tic, 0, repr(last)


def main():
    tics = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        for tic, n, err in ex.map(query, tics):
            print(tic, n, err, flush=True)
    rows = []
    for tic in tics:
        j = json.load(open(CACHE / f"products_{tic}.json"))
        for x in j.get("data", []):
            u = str(x.get("dataURL", ""))
            prov = x.get("provenance_name")
            if prov not in ("SPOC", "TESS-SPOC", "QLP"):
                continue
            if not u.endswith(".fits"):
                continue
            if "dvt" in u or "fast" in u:
                continue
            rows.append(
                dict(
                    tic=tic,
                    provenance=prov,
                    sector=int(x["sequence_number"]),
                    exptime=float(x.get("t_exptime") or 0),
                    tmin=float(x.get("t_min") or 0),
                    tmax=float(x.get("t_max") or 0),
                    dataURL=u,
                    filename=u.split("/")[-1],
                    obs_id=x.get("obs_id"),
                )
            )
    d = pd.DataFrame(rows)
    d.to_csv(CACHE / "tess_products_summary.csv", index=False)
    if len(d):
        print(d.groupby(["tic", "provenance"]).size().unstack(fill_value=0).to_string())
        print("\nTESS-SPOC/QLP exptime counts:")
        print(d.groupby(["provenance", "exptime"]).size().to_string())


if __name__ == "__main__":
    main()
