import requests, json, time, sys
URL = "https://mast.stsci.edu/api/v0/invoke"
tic = sys.argv[1] if len(sys.argv) > 1 else "349202681"
req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
       "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_id,obs_collection,project,instrument_name,dataproduct_type,obsid",
                  "filters": [{"paramName": "target_name", "values": [tic]},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
t = time.time()
try:
    r = requests.post(URL, data={"request": json.dumps(req)}, timeout=(10, 45))
    print(r.status_code, len(r.content), round(time.time() - t, 1), r.text[:400])
    if r.status_code == 200:
        j = r.json()
        d = j.get("data", [])
        print("rows", len(d))
        for row in d[:8]:
            print(row.get("provenance_name"), row.get("sequence_number"), row.get("t_exptime"), row.get("dataURL"))
except Exception as e:
    print("ERR", repr(e)[:300], round(time.time() - t, 1))
