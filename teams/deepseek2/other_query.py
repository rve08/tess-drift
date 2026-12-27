"""MAST TESS light-curve product list + TIC info for the ten other planet stars."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"
OUT.mkdir(parents=True, exist_ok=True)

TICS = [274182408, 396170777, 56023695, 61656788, 252497283,
        196989952, 343127696, 64366964, 286310830, 399127035]


def caom_query(tic):
    url = "https://mast.stsci.edu/api/v0/invoke"
    filters = [
        {"paramName": "target_name", "values": [str(tic)]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
    ]
    cols = ("obs_id,obs_collection,target_name,sequence_number,provenance_name,"
            "s_ra,s_dec,dataproduct_type,t_exptime,dataURL,obsid")
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
           "page": 1, "params": {"columns": cols, "filters": filters}}
    last = None
    for attempt in range(5):
        try:
            r = requests.post(url, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            return pd.DataFrame(r.json()["data"])
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:200]
            print("retry", tic, last, flush=True)
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"CAOM query failed for {tic}: {last}")


def main():
    frames = []
    for tic in TICS:
        df = caom_query(tic)
        df["tic"] = tic
        print(tic, len(df), flush=True)
        if len(df):
            print(df.groupby(["provenance_name", "t_exptime"]).size().to_string(), flush=True)
        frames.append(df)
        time.sleep(1)
    allp = pd.concat(frames, ignore_index=True)
    allp.to_csv(OUT / "mast_products_all.csv", index=False)
    print("total", len(allp))

    # TIC info
    from astroquery.mast import Catalogs
    info = {}
    for tic in TICS:
        rec = {}
        try:
            c = Catalogs.query_criteria(catalog="TIC", ID=str(tic), pagesize=10).to_pandas()
            t = c.iloc[0]
            for k in ["ra", "dec", "Tmag", "Vmag", "Bmag", "Teff", "e_Teff", "rad", "e_rad",
                      "mass", "e_mass", "d", "plx", "e_plx", "GAIA", "contratio", "numcont",
                      "TWOMASS", "TYC", "logg", "e_logg"]:
                if k in c.columns:
                    v = t[k]
                    try:
                        v = None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
                    except Exception:
                        v = str(v)
                    rec[k] = v
            print(tic, rec.get("ra"), rec.get("dec"), "Tmag", rec.get("Tmag"),
                  "Teff", rec.get("Teff"), "rad", rec.get("rad"), "mass", rec.get("mass"),
                  "GAIA", rec.get("GAIA"), flush=True)
        except Exception as exc:  # noqa: BLE001
            rec["tic_error"] = repr(exc)[:300]
            print(tic, "TIC error", repr(exc)[:200], flush=True)
        info[str(tic)] = rec
        (OUT / "info.json").write_text(json.dumps(info, indent=1, default=str))
    print("done", len(info))


if __name__ == "__main__":
    main()
