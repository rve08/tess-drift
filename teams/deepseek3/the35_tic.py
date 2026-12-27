"""54-ds3-a: TIC identity + TIC contamination for the 35 (rule V3), and the
TESS product lists for the 12 best stayers.

Writes the35_tic.csv and the35_tess_products.csv.
"""
from __future__ import annotations

import json
import math
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "the35"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"

COLS = ("ID,ra,dec,Tmag,GAIA,Teff,rad,mass,contratio,Vmag,pmRA,pmDEC,plx,"
        "e_plx,TYC,TWOMASS,d,logg,lum,BPmag,RPmag")


def post(req, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as exc:
            print("retry", repr(exc)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError("MAST request failed")


def main():
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    g = pd.read_csv(TEAM.parent / "deepseek" / "gaia_194.csv", dtype={"source_id": str})
    f = r[r.flag1_robust == True].merge(g[["source_id", "ra", "dec"]],
                                         on="source_id", how="left")
    rows = []
    for _, t in f.iterrows():
        ra, dec = float(t.ra), float(t.dec)
        req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json",
               "pagesize": 50,
               "params": {"columns": COLS,
                          "filters": [
                              {"paramName": "ra", "values": [{"min": ra - 0.0005, "max": ra + 0.0005}]},
                              {"paramName": "dec", "values": [{"min": dec - 0.0005, "max": dec + 0.0005}]}]}}
        j = post(req)
        data = pd.DataFrame(j.get("data", []))
        if len(data):
            sep = (((data.ra - ra) * 3600 * abs(math.cos(math.radians(dec)))) ** 2
                   + ((data.dec - dec) * 3600) ** 2) ** 0.5
            data["sep_arcsec"] = sep
            pick = data.sort_values("sep_arcsec").iloc[0].to_dict()
        else:
            pick = {}
        pick["source_id"] = t.source_id
        pick["rank_right"] = int(t.rank_right)
        pick["gaia_ra"] = ra
        pick["gaia_dec"] = dec
        rows.append(pick)
        print(t.source_id, "->", pick.get("ID"), "sep", round(float(pick.get("sep_arcsec", 99)), 3),
              "Tmag", pick.get("Tmag"), "contratio", pick.get("contratio"), flush=True)
    tic = pd.DataFrame(rows)
    tic.to_csv(TEAM / "the35_tic.csv", index=False)

    stay = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    stay = stay[stay.stay == True].sort_values("rank_right").head(12)
    prods = []
    for _, t in tic[tic.source_id.isin(stay.source_id)].iterrows():
        ticid = str(int(t["ID"]))
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 3000,
               "params": {"columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection,target_name",
                          "filters": [
                              {"paramName": "target_name", "values": [ticid]},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
        j = post(req)
        rows2 = []
        for x in j.get("data", []):
            u = str(x.get("dataURL", ""))
            if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits") \
                    and "dvt" not in u and "fast" not in u:
                rows2.append(dict(source_id=t.source_id, tic=ticid,
                                  provenance=x.get("provenance_name"),
                                  sector=int(x["sequence_number"]),
                                  exptime=float(x.get("t_exptime") or 0),
                                  tmin=float(x.get("t_min") or 0),
                                  tmax=float(x.get("t_max") or 0),
                                  dataURL=u, filename=u.split("/")[-1], obs_id=x.get("obs_id")))
        d = pd.DataFrame(rows2)
        if len(d):
            prods.append(d)
            print(ticid, "products", len(d), d.groupby("provenance").size().to_dict(),
                  "sectors", sorted(d.sector.unique().tolist()), flush=True)
        else:
            print(ticid, "NO TESS PRODUCTS", flush=True)
    if prods:
        pd.concat(prods, ignore_index=True).to_csv(TEAM / "the35_tess_products.csv", index=False)


if __name__ == "__main__":
    main()
