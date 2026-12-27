"""Resolve the two TIC Gaia ids that returned no gaia_source row, by position."""
import io
import pathlib

import pandas as pd
import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden" / "gaia"
tic = pd.read_csv(OUT.parent / "tic_info.csv", dtype={"GAIA": str, "ID": str})
U = "https://gea.esac.esa.int/tap-server/tap/sync"


def q(sql):
    r = requests.get(U, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                "QUERY": sql}, timeout=120)
    print(r.status_code, len(r.text))
    if r.status_code == 200 and "," in r.text.splitlines()[0]:
        return pd.read_csv(io.StringIO(r.text))
    print(r.text[:500])
    return None


for _, row in tic.iterrows():
    # see if the given id exists
    d = q(f"SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,parallax,pmra,pmdec,ruwe "
          f"FROM gaiadr4.gaia_source WHERE source_id={row.GAIA}")
    if d is not None and len(d):
        print(row.ID, "direct ok", row.GAIA)
        continue
    print(row.ID, "direct missing", row.GAIA, "cone search")
    d = q(f"SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,parallax,pmra,pmdec,ruwe "
          f"FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.02))=1")
    if d is not None:
        print(d.to_string(index=False))
        d["tic"] = row.ID
        d.to_csv(OUT / f"cone_{row.ID}.csv", index=False)
