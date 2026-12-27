"""TIC catalogue lookup for the eight new hidden-star targets (job 29-ds-c)."""
import json
import pathlib
import time

import pandas as pd
import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden"
OUT.mkdir(parents=True, exist_ok=True)
TICS = ["373241833", "351246771", "22042280", "152177726",
        "79180548", "380393525", "130734172", "92628769"]
URL = "https://mast.stsci.edu/api/v0/invoke"
COLS = ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,plx,"
        "e_pmRA,e_pmDEC,e_plx,TYC,TWOMASS,d,logg,lum")

req = {
    "service": "Mast.Catalogs.Filtered.Tic",
    "format": "json",
    "pagesize": 100,
    "params": {"columns": COLS, "filters": [{"paramName": "ID", "values": TICS}]},
}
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
rows = j.get("data", [])
print("rows", len(rows))
df = pd.DataFrame(rows)
if len(df) == 0:
    print(json.dumps(j)[:2000])
df.to_csv(OUT / "tic_info.csv", index=False)
print(df[["ID", "ra", "dec", "Tmag", "GAIA", "Teff", "rad", "mass"]].to_string(index=False))
missing = set(TICS) - set(df.ID.astype(str)) if len(df) else set(TICS)
if missing:
    print("MISSING", sorted(missing))
