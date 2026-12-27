"""TIC lookup for the eight kill-next-hidden targets (job 35-ds3)."""
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_next_hidden"
OUT.mkdir(parents=True, exist_ok=True)
TICS = ["390299306", "190498704", "45813458", "32304746", "144637761",
        "122501841", "50492743", "278520683"]
URL = "https://mast.stsci.edu/api/v0/invoke"
COLS = ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,plx,"
        "e_pmRA,e_pmDEC,e_plx,TYC,TWOMASS,d,logg,lum")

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
print(df[["ID", "ra", "dec", "Tmag", "GAIA", "Teff", "rad", "mass"]].to_string(index=False))
missing = set(TICS) - set(df.ID.astype(str))
print("MISSING", missing)
