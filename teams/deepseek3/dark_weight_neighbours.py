import io
import time

import pandas as pd
import requests

sql = (
    "SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,"
    "pmra,pmdec,ruwe,phot_variable_flag,astrometry_origin "
    "FROM gaiadr4.gaia_source WHERE "
    "CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',309.5295037,58.9190683,0.02))=1"
)
for k in range(5):
    r = requests.get("https://gea.esac.esa.int/tap-server/tap/sync",
                     params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                     timeout=(20, 120))
    print(r.status_code, len(r.text), flush=True)
    if r.status_code == 200 and len(r.text) > 20:
        d = pd.read_csv(io.StringIO(r.text))
        break
    time.sleep(6)
else:
    raise SystemExit("TAP failed")
print(d.sort_values("phot_g_mean_mag").to_string(index=False))
d.to_csv("teams/deepseek3/cache/dark_weight/gaia/neighbours_30arcsec.csv", index=False)
