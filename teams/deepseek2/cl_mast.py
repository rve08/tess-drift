"""48-ds2-a: batched MAST CAOM timeseries query for all nine TICs."""
import json, pathlib, time
import pandas as pd, requests
OUT = pathlib.Path("teams/deepseek2/cache/changing_leads")
URL = "https://mast.stsci.edu/api/v0/invoke"
IDS = ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
       "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_id,obs_collection,project,instrument_name,dataproduct_type,obsid",
                  "filters": [{"paramName": "target_name", "values": IDS},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
for k in range(5):
    t0 = time.time()
    try:
        rr = requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, 240))
        print("try", k + 1, rr.status_code, len(rr.content), round(time.time() - t0, 1), flush=True)
        if rr.status_code == 200:
            d = pd.DataFrame(rr.json().get("data", []))
            print("rows", len(d), "by tic", d.target_name.value_counts().to_dict(), flush=True)
            if len(d):
                d["tic"] = d.target_name.astype(str)
                d.to_csv(OUT / "mast_products_all.csv", index=False)
                lc = d[d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))].copy()
                lc["sector"] = pd.to_numeric(lc.sequence_number, errors="coerce")
                lc.to_csv(OUT / "mast_products.csv", index=False)
                print(lc.groupby(["tic", "provenance_name"]).agg(n=("sector", "size"), sectors=("sector", lambda s: sorted(set(int(x) for x in s.dropna()))), exptimes=("t_exptime", lambda s: sorted(set(float(x) for x in s)))).to_string())
                break
    except Exception as e:
        print("ERR", repr(e)[:200], round(time.time() - t0, 1), flush=True)
    time.sleep(5)
print("done")
