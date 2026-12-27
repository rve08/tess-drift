"""48-ds2-0: basic catalogue info for the two targets and their neighbours.

Writes cache/kill_two_tippers/info.json and mast_products.csv.
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
from astroquery.mast import Catalogs

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_tippers"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"

TARGETS = {
    "349202681": dict(tic="349202681", gaia_dr4="5615836663438325632"),
    "453535118": dict(tic="453535118", gaia_dr4="6064520386343724032"),
}

info = {}
for tic, meta in TARGETS.items():
    rec = {"tic": tic, "gaia_dr4": meta["gaia_dr4"]}
    try:
        c = Catalogs.query_criteria(catalog="TIC", ID=tic, pagesize=10)
        d = c.to_pandas()
        r = d.iloc[0]
        rec["n_tic_rows"] = int(len(d))
        for k in ["ID", "ra", "dec", "Tmag", "Vmag", "Bmag", "Teff", "rad", "mass", "d",
                  "plx", "e_plx", "GAIA", "TWOMASS", "ALLWISE", "contratio", "numcont",
                  "e_Tmag", "e_Vmag", "e_Bmag", "version", "HIP", "TYC", "KIC"]:
            if k in d.columns:
                v = r[k]
                try:
                    v = None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
                except Exception:
                    v = str(v)
                rec["TIC_" + k] = v
    except Exception as e:
        rec["tic_error"] = repr(e)[:300]
    # neighbours from the TIC catalogue within 2 arcmin
    try:
        ra, dec = float(rec["TIC_ra"]), float(rec["TIC_dec"])
        cc = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=2.0 / 60.0, catalog="TIC")
        nd = cc.to_pandas()
        nd["sep_arcsec"] = 3600.0 * np.hypot((nd.ra - ra) * np.cos(np.radians(dec)), nd.dec - dec)
        nd["is_target"] = nd.ID.astype(str) == tic
        cols = [c for c in ["ID", "ra", "dec", "Tmag", "sep_arcsec", "contratio", "GAIA", "TWOMASS",
                            "is_target", "Teff", "rad", "mass", "plx"] if c in nd.columns]
        nd = nd[cols].sort_values("sep_arcsec")
        rec["n_neighbours_2arcmin"] = int(len(nd))
        rec["nearest_neighbours"] = nd.head(25).to_dict("records")
        nd.to_csv(OUT / f"neighbours_tic_{tic}.csv", index=False)
        print(tic, "TIC ra dec", ra, dec, "Tmag", rec.get("TIC_Tmag"), "neigh", len(nd), flush=True)
    except Exception as e:
        rec["neighbour_error"] = repr(e)[:300]
        print(tic, "neighbour error", e, flush=True)
    info[tic] = rec
    (OUT / "info.json").write_text(json.dumps(info, indent=1, default=str))

# MAST CAOM timeseries products for both TICs
rows = []
for tic in TARGETS:
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 100000,
           "params": {"columns": "target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_id,obs_collection,project,instrument_name,dataproduct_type,obsid",
                      "filters": [{"paramName": "target_name", "values": [tic]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    for k in range(4):
        try:
            rr = requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, 180))
            jj = rr.json()
            d = pd.DataFrame(jj.get("data", []))
            break
        except Exception as e:
            print("mast retry", tic, repr(e)[:200], flush=True)
            time.sleep(3 + 3 * k)
    else:
        d = pd.DataFrame()
    d["tic"] = tic
    rows.append(d)
    print("MAST", tic, len(d), flush=True)
prod = pd.concat(rows, ignore_index=True)
if len(prod):
    prod["is_lc"] = prod.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))
    prod.to_csv(OUT / "mast_products_all.csv", index=False)
    lc = prod[prod.is_lc].copy()
    lc["sector"] = pd.to_numeric(lc.sequence_number, errors="coerce")
    lc.to_csv(OUT / "mast_products.csv", index=False)
    for tic in TARGETS:
        d = lc[lc.tic == tic]
        print("====", tic, "LC products", len(d))
        if len(d):
            g = d.groupby("provenance_name").agg(n=("sector", "size"), sectors=("sector", lambda s: sorted(set(int(x) for x in s.dropna()))), exptimes=("t_exptime", lambda s: sorted(set(float(x) for x in s))))
            print(g.to_string())
print("saved", OUT / "info.json")
