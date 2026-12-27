"""51-ds3-b: TIC metadata and TESS product lists for the four claimed tippers."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_four_tippers"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"
TICS = ["311730600", "343482122", "386212252", "115396972"]
COLS = ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,plx,e_plx,TYC,"
        "TWOMASS,d,logg,lum,BPmag,RPmag")


def post(req, tries=5):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=240)
            r.raise_for_status()
            j = r.json()
            if j.get("status") != "ERROR":
                return j
            print("MAST ERROR retry", k, j.get("msg"), flush=True)
        except Exception as exc:
            print("retry", repr(exc)[:200], flush=True)
        time.sleep(4 * (k + 1))
    raise RuntimeError("MAST request failed")


def main():
    req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "pagesize": 100,
           "params": {"columns": COLS, "filters": [{"paramName": "ID", "values": TICS}]}}
    j = post(req)
    tic = pd.DataFrame(j.get("data", []))
    tic.to_csv(OUT / "tic_info.csv", index=False)
    print("TIC rows", len(tic), flush=True)
    if len(tic):
        print(tic[["ID", "ra", "dec", "Tmag", "GAIA", "Teff", "rad", "mass", "contratio", "Vmag"]].to_string(index=False), flush=True)
    for ticid in TICS:
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 3000,
               "params": {"columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection,target_name",
                          "filters": [{"paramName": "target_name", "values": [ticid]},
                                      {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
        j = post(req)
        (OUT / f"tess_raw_{ticid}.json").write_text(json.dumps(j), encoding="utf-8")
        rows = []
        for x in j.get("data", []):
            u = str(x.get("dataURL", ""))
            if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits") and "dvt" not in u and "fast" not in u:
                rows.append(dict(tic=ticid, provenance=x.get("provenance_name"),
                                 sector=int(x["sequence_number"]),
                                 exptime=float(x.get("t_exptime") or 0),
                                 tmin=float(x.get("t_min") or 0), tmax=float(x.get("t_max") or 0),
                                 dataURL=u, filename=u.split("/")[-1], obs_id=x.get("obs_id")))
        d = pd.DataFrame(rows)
        d.to_csv(OUT / f"tess_products_{ticid}.csv", index=False)
        if len(d):
            print(ticid, "products", len(d), d.groupby("provenance").size().to_dict(),
                  "sectors", sorted(d.sector.unique().tolist()), flush=True)
            print(d.groupby(["provenance", "exptime"]).size().to_dict(), flush=True)
        else:
            print(ticid, "NO usable TESS products", flush=True)


if __name__ == "__main__":
    main()
