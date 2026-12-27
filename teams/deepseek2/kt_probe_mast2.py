import requests, json, time, sys
URL = "https://mast.stsci.edu/api/v0/invoke"
probes = {}
# 1 cone search
probes["cone"] = {"service": "Mast.Caom.Cone", "format": "json", "pagesize": 2000,
                  "params": {"ra": 114.347413, "dec": -22.952332, "radius": 0.003}}
# 2 certified products by target_name only
probes["filtered_tn_only"] = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
                  "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_collection,dataproduct_type",
                             "filters": [{"paramName": "target_name", "values": ["TIC 349202681"]}]}}
probes["filtered_tn_nospace"] = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
                  "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_collection,dataproduct_type",
                             "filters": [{"paramName": "target_name", "values": ["349202681"]}]}}
# 3 products by obs_id maybe from TIC? skip
for name, req in probes.items():
    t = time.time()
    try:
        r = requests.post(URL, data={"request": json.dumps(req)}, timeout=(8, 25))
        j = r.json() if r.status_code == 200 else {}
        d = j.get("data", [])
        print(name, r.status_code, len(r.content), round(time.time() - t, 1), "rows", len(d), "keys", list(j.keys())[:5], flush=True)
        if d:
            print("  cols", list(d[0].keys())[:20], flush=True)
            ts = [x for x in d if "timeseries" in str(x.get("dataproduct_type", ""))]
            print("  timeseries", len(ts), flush=True)
            for x in ts[:6]:
                print("   ", x.get("target_name"), x.get("provenance_name"), x.get("sequence_number"), x.get("t_exptime"), str(x.get("dataURL"))[-70:], flush=True)
    except Exception as e:
        print(name, "ERR", repr(e)[:160], round(time.time() - t, 1), flush=True)
