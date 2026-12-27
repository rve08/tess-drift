import json, sys, time
import pandas as pd
import requests

infile, outfile = sys.argv[1], sys.argv[2]
ids = pd.read_csv(infile, dtype={"tic": str})["tic"].dropna().astype(str).tolist()
req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
       "params": {"columns": "obsid,target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_collection,dataproduct_type,s_ra,s_dec,t_min,t_max",
                  "filters": [{"paramName": "target_name", "values": ids}]}}
for k in range(6):
    try:
        r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, timeout=(30, 400))
        print("http", r.status_code, len(r.content), flush=True)
        j = r.json()
        if j.get("status") == "ERROR":
            print("API error", j.get("msg"), flush=True); time.sleep(8 * (k + 1)); continue
        with open(outfile, "w", encoding="utf-8") as f:
            json.dump(j, f)
        d = pd.DataFrame(j["data"])
        print("rows", len(d), "tics", d.target_name.nunique() if len(d) else 0, flush=True)
        print(d.groupby("provenance_name").size().to_string(), flush=True)
        raise SystemExit(0)
    except SystemExit:
        raise
    except Exception as e:
        print("ERR", repr(e)[:200], flush=True); time.sleep(8 * (k + 1))
raise SystemExit(1)
