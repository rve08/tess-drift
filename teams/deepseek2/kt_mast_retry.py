"""Retry the MAST CAOM timeseries query for TIC 453535118 (and merge with saved rows)."""
import json, pathlib, time, sys
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_tippers"
URL = "https://mast.stsci.edu/api/v0/invoke"
info = json.loads((OUT / "info.json").read_text())

def query(filters, tries=6, read_timeout=240):
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
           "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_id,obs_collection,project,instrument_name,dataproduct_type,obsid",
                      "filters": filters}}
    for k in range(tries):
        t = time.time()
        try:
            with requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, read_timeout)) as r:
                print("try", k + 1, r.status_code, len(r.content), round(time.time() - t, 1), flush=True)
                if r.status_code == 200:
                    return pd.DataFrame(r.json().get("data", []))
        except Exception as e:
            print("try", k + 1, "ERR", repr(e)[:160], round(time.time() - t, 1), flush=True)
        time.sleep(5)
    return None

tic = sys.argv[1] if len(sys.argv) > 1 else "453535118"
filters = [{"paramName": "target_name", "values": [tic]},
           {"paramName": "dataproduct_type", "values": ["timeseries"]}]
d = query(filters)
if d is None or (len(d) == 0):
    print("target_name query empty/failed, trying cone search by coordinates", flush=True)
    filters = [{"paramName": "s_ra", "values": [{"min": info[tic]["TIC_ra"] - 0.005, "max": info[tic]["TIC_ra"] + 0.005}]},
               {"paramName": "s_dec", "values": [{"min": info[tic]["TIC_dec"] - 0.005, "max": info[tic]["TIC_dec"] + 0.005}]},
               {"paramName": "dataproduct_type", "values": ["timeseries"]}]
    d = query(filters)
if d is None:
    print("FAILED"); sys.exit(1)
d["tic"] = tic
d["is_lc"] = d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))
prev = pd.read_csv(OUT / "mast_products_all.csv")
prev = prev[prev.tic.astype(str) != tic]
allp = pd.concat([prev, d], ignore_index=True)
allp.to_csv(OUT / "mast_products_all.csv", index=False)
lc = allp[allp.is_lc].copy()
lc["sector"] = pd.to_numeric(lc.sequence_number, errors="coerce")
lc.to_csv(OUT / "mast_products.csv", index=False)
for t in sorted(allp.tic.astype(str).unique()):
    dd = lc[lc.tic.astype(str) == t]
    print("====", t, "LC products", len(dd))
    if len(dd):
        g = dd.groupby("provenance_name").agg(n=("sector", "size"), sectors=("sector", lambda s: sorted(set(int(x) for x in s.dropna()))), exptimes=("t_exptime", lambda s: sorted(set(float(x) for x in s))))
        print(g.to_string())
    print(dd[["provenance_name", "sector", "t_exptime", "dataURL"]].to_string(index=False))
