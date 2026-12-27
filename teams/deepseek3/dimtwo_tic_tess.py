"""TIC metadata and TESS product list for the two 48-ds3-b targets."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "two_dim"
OUT.mkdir(parents=True, exist_ok=True)
TICS = ["23871462", "146379120"]
URL = "https://mast.stsci.edu/api/v0/invoke"
COLS = ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,plx,"
        "e_pmRA,e_pmDEC,e_plx,TYC,TWOMASS,d,logg,lum,BPmag,RPmag")

req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "pagesize": 100,
       "params": {"columns": COLS, "filters": [{"paramName": "ID", "values": TICS}]}}
for k in range(4):
    try:
        r = requests.post(URL, data={"request": json.dumps(req)}, timeout=120)
        r.raise_for_status()
        j = r.json()
        break
    except Exception as e:
        print("retry", repr(e)[:200], flush=True)
        time.sleep(3 * (k + 1))
else:
    raise SystemExit("TIC query failed")
df = pd.DataFrame(j.get("data", []))
print("rows", len(df))
df.to_csv(OUT / "tic_info.csv", index=False)
print(df[["ID", "ra", "dec", "Tmag", "GAIA", "Teff", "rad", "mass", "contratio"]].to_string(index=False))
print("MISSING", set(TICS) - set(df.ID.astype(str)))

for tic in TICS:
    req2 = {
        "service": "Mast.Caom.Filtered", "format": "json", "pagesize": 2000,
        "params": {
            "columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection",
            "filters": [
                {"paramName": "target_name", "values": [tic]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
            ],
        },
    }
    for k in range(4):
        try:
            r = requests.post(URL, data={"request": json.dumps(req2)}, timeout=180)
            r.raise_for_status()
            jj = r.json()
            break
        except Exception as e:
            print("retry tess", tic, repr(e)[:200], flush=True)
            time.sleep(3 * (k + 1))
    else:
        print("TESS query failed", tic)
        continue
    (OUT / f"tess_products_{tic}.json").write_text(json.dumps(jj), encoding="utf-8")
    rows = []
    for x in jj.get("data", []):
        u = str(x.get("dataURL", ""))
        if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits") and "dvt" not in u and "fast" not in u:
            rows.append(dict(provenance=x.get("provenance_name"), sector=int(x["sequence_number"]),
                             exptime=float(x.get("t_exptime") or 0), tmin=float(x.get("t_min") or 0),
                             tmax=float(x.get("t_max") or 0), dataURL=u,
                             filename=u.split("/")[-1], obs_id=x.get("obs_id")))
    d = pd.DataFrame(rows)
    d.to_csv(OUT / f"tess_products_{tic}.csv", index=False)
    print("TESS", tic, "products", len(d), "sectors", sorted(d.sector.unique()) if len(d) else [])
