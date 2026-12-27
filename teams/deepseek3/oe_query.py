"""57-ds3-a: TIC 66033395 TIC metadata and MAST TESS product list (own query)."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"
TIC = "66033395"


def post(req, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001
            print("retry", repr(exc)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError("MAST request failed")


def main():
    # 1. TIC catalogue row
    req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "pagesize": 10,
           "params": {"columns": ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,"
                                  "plx,e_plx,TYC,TWOMASS,d,logg,lum,BPmag,RPmag"),
                      "filters": [{"paramName": "ID", "values": [int(TIC)]}]}}
    j = post(req)
    (OUT / "tic_row.json").write_text(json.dumps(j), encoding="utf-8")
    d = pd.DataFrame(j.get("data", []))
    print("TIC row:", d.to_dict("records"), flush=True)
    d.to_csv(OUT / "tic_row.csv", index=False)

    # 2. all TESS timeseries products
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 3000,
           "params": {"columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection,target_name",
                      "filters": [{"paramName": "target_name", "values": [TIC]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    j = post(req)
    (OUT / "tess_products_raw.json").write_text(json.dumps(j), encoding="utf-8")
    rows = []
    for x in j.get("data", []):
        u = str(x.get("dataURL", ""))
        rows.append(dict(provenance=str(x.get("provenance_name")), sector=x.get("sequence_number"),
                         exptime=x.get("t_exptime"), tmin=x.get("t_min"), tmax=x.get("t_max"),
                         dataURL=u, filename=u.split("/")[-1], obs_id=x.get("obs_id"),
                         collection=x.get("obs_collection")))
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "tess_products_all.csv", index=False)
    if len(d):
        print("n products", len(d), flush=True)
        print(d.groupby("provenance").size().to_string(), flush=True)
        print(d.groupby(["provenance", "sector"]).size().to_string(), flush=True)
        sel = d[d.provenance.isin(["SPOC", "TESS-SPOC", "QLP", "TARS"]) & d.dataURL.str.endswith(".fits")
                & ~d.dataURL.str.contains("dvt|fast")]
        sel.to_csv(OUT / "tess_products_sel.csv", index=False)
        print("selected", len(sel), flush=True)
        print(sel[["provenance", "sector", "exptime", "filename"]].to_string(), flush=True)


if __name__ == "__main__":
    main()
