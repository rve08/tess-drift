"""48-ds2-a: target info + MAST TESS products for the nine changing-eclipse leads."""
from __future__ import annotations
import json, pathlib, time
import numpy as np, pandas as pd, requests
from astroquery.mast import Catalogs

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "changing_leads"; OUT.mkdir(parents=True, exist_ok=True)
SRC = TEAM / "changing_eclipses.csv"
d = pd.read_csv(SRC, dtype={"tic": str, "gaia": str})
IDS = ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
d = d[d.tic.isin(IDS)].copy()
d.to_csv(OUT / "leads.csv", index=False)
info = {}
for tic, r in zip(d.tic, d.to_dict("records")):
    rec = {k: r[k] for k in d.columns}
    try:
        c = Catalogs.query_criteria(catalog="TIC", ID=tic, pagesize=10).to_pandas()
        t = c.iloc[0]
        for k in ["ra", "dec", "Tmag", "Vmag", "Bmag", "Teff", "rad", "mass", "d", "plx", "e_plx", "GAIA", "contratio", "numcont", "TWOMASS", "TYC"]:
            if k in c.columns:
                v = t[k]
                try:
                    v = None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
                except Exception:
                    v = str(v)
                rec["TIC_" + k] = v
        print(tic, rec.get("TIC_ra"), rec.get("TIC_dec"), "Tmag", rec.get("TIC_Tmag"), "Teff", rec.get("TIC_Teff"), "P_in", r.P_in, "P_out", r.P_out, flush=True)
    except Exception as e:
        rec["tic_error"] = repr(e)[:200]; print(tic, "TIC error", e, flush=True)
    info[tic] = rec
    (OUT / "info.json").write_text(json.dumps(info, indent=1, default=str))

# MAST CAOM timeseries products, one TIC at a time with retry; save after every star
URL = "https://mast.stsci.edu/api/v0/invoke"
prod_path = OUT / "mast_products_all.csv"
rows = []
if prod_path.exists():
    rows = pd.read_csv(prod_path, low_memory=False).to_dict("records")
done = set(str(x["tic"]) for x in rows)
for tic in IDS:
    if tic in done:
        print("mast already", tic); continue
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
           "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_id,obs_collection,project,instrument_name,dataproduct_type,obsid",
                      "filters": [{"paramName": "target_name", "values": [tic]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    dd = None
    for k in range(4):
        t0 = time.time()
        try:
            rr = requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, 90))
            print("mast", tic, "try", k + 1, rr.status_code, len(rr.content), round(time.time() - t0, 1), flush=True)
            if rr.status_code == 200:
                dd = pd.DataFrame(rr.json().get("data", [])); break
        except Exception as e:
            print("mast err", tic, repr(e)[:120], flush=True)
        time.sleep(3)
    if dd is None:
        print("MAST failed", tic); continue
    if len(dd):
        dd["tic"] = tic
        rows += dd.to_dict("records")
    pd.DataFrame(rows).to_csv(prod_path, index=False)
    print("  rows saved", len(rows), "for", tic, len(dd), flush=True)
    time.sleep(1)
print("done info/mast")
