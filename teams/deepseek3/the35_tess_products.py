"""54-ds3-a: TESS product list for the final staying sample (rule section 2)."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "the35"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"


def post(req, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as exc:
            print("retry", repr(exc)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError("MAST request failed")


def main():
    v = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    stay = v[v.stay == True].sort_values("rank_right")
    prods = []
    for _, t in stay.iterrows():
        ticid = str(int(t.tic))
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 3000,
               "params": {"columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection,target_name",
                          "filters": [
                              {"paramName": "target_name", "values": [ticid]},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
        j = post(req)
        rows2 = []
        for x in j.get("data", []):
            u = str(x.get("dataURL", ""))
            if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits") \
                    and "dvt" not in u and "fast" not in u:
                rows2.append(dict(source_id=t.source_id, tic=ticid,
                                  provenance=x.get("provenance_name"),
                                  sector=int(x["sequence_number"]),
                                  exptime=float(x.get("t_exptime") or 0),
                                  tmin=float(x.get("t_min") or 0),
                                  tmax=float(x.get("t_max") or 0),
                                  dataURL=u, filename=u.split("/")[-1], obs_id=x.get("obs_id")))
        d = pd.DataFrame(rows2)
        if len(d):
            prods.append(d)
            print(t.source_id, ticid, "products", len(d),
                  d.groupby("provenance").size().to_dict(),
                  "sectors", sorted(d.sector.unique().tolist()), flush=True)
        else:
            print(t.source_id, ticid, "NO TESS PRODUCTS", flush=True)
    pd.concat(prods, ignore_index=True).to_csv(TEAM / "the35_tess_products_final.csv", index=False)


if __name__ == "__main__":
    main()
