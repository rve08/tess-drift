"""Cone search 152177726 (and re-check 373241833) in Gaia DR4 with retries."""
import io
import pathlib
import time

import pandas as pd
import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden" / "gaia"
tic = pd.read_csv(OUT.parent / "tic_info.csv", dtype={"GAIA": str, "ID": str})
U = "https://gea.esac.esa.int/tap-server/tap/sync"
for ticid in ["152177726", "373241833"]:
    row = tic[tic.ID == ticid].iloc[0]
    sql = ("SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,"
           "parallax,pmra,pmdec,ruwe FROM gaiadr4.gaia_source "
           f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.02))=1")
    for k in range(8):
        try:
            r = requests.get(U, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                         "FORMAT": "csv", "QUERY": sql}, timeout=180)
            print(ticid, k, r.status_code, len(r.text), flush=True)
            if r.status_code == 200 and r.text.startswith("source_id"):
                d = pd.read_csv(io.StringIO(r.text))
                d["tic"] = ticid
                d["sep_arcsec"] = (((d.ra - row.ra) * 3600 * abs(__import__("math").cos(__import__("math").radians(row.dec)))) ** 2
                                   + ((d.dec - row.dec) * 3600) ** 2) ** 0.5
                d.to_csv(OUT / f"cone_{ticid}.csv", index=False)
                print(d.sort_values("sep_arcsec").head(6).to_string(index=False))
                break
        except Exception as e:
            print("retry", repr(e)[:120], flush=True)
        time.sleep(6 * (k + 1))
