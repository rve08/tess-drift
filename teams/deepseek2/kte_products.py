"""Query MAST for TESS time-series products for the ten kill-the-eight TICs (cone search)."""
import json, pathlib, time
import pandas as pd
import requests
from astroquery.mast import Catalogs

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_the_eight"
OUT.mkdir(parents=True, exist_ok=True)
T = "https://mast.stsci.edu/api/v0/invoke"
TICS = ["207496306", "141621375", "331549024", "144767136", "137752520",
        "365680941", "462488564", "264218477", "307047854", "267897033"]

# TIC metadata
rows = []
for tic in TICS:
    r = Catalogs.query_criteria(catalog="TIC", ID=tic)
    x = r[0]
    rows.append(dict(tic=tic, ra=float(x['ra']), dec=float(x['dec']), Tmag=float(x['Tmag']),
                     GAIA=str(x['GAIA']), Teff=float(x['Teff']) if x['Teff'] is not None else None,
                     Vmag=float(x['Vmag']) if x['Vmag'] is not None else None))
meta = pd.DataFrame(rows)
meta.to_csv(OUT / "tic_meta.csv", index=False)
print(meta.to_string(index=False), flush=True)

for _, m in meta.iterrows():
    tic = m['tic']
    dest = OUT / f"tess_{tic}_products.csv"
    if dest.exists() and dest.stat().st_size > 100:
        print(tic, "cached", dest.stat().st_size, flush=True); continue
    ra, dec = m['ra'], m['dec']
    filters = [{"paramName": "s_ra", "values": [{"min": ra - 0.008, "max": ra + 0.008}]},
               {"paramName": "s_dec", "values": [{"min": dec - 0.008, "max": dec + 0.008}]},
               {"paramName": "dataproduct_type", "values": ["timeseries"]}]
    cols = ("obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,"
            "dataproduct_type,t_exptime,dataURL")
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
           "params": {"columns": cols, "filters": filters}}
    try:
        r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
        d = pd.DataFrame(r.json().get("data", [])) if r.status_code == 200 else pd.DataFrame()
    except Exception as e:
        print(tic, "ERR", repr(e)[:200], flush=True); continue
    if len(d):
        d['target_name'] = d['target_name'].astype(str)
        d = d[d.target_name == tic]
    d.to_csv(dest, index=False)
    if len(d):
        g = d.groupby(["provenance_name", "t_exptime"]).size().to_dict()
        print(tic, "rows", len(d), g, flush=True)
    else:
        print(tic, "rows 0 status", r.status_code, flush=True)
    time.sleep(1)
