"""Find TIC ids for the two candidates (MAST TIC, not ASAS-SN)."""
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
import json

STARS = {"C": (117.097641, -34.384836), "W": (106.204469, -7.849172)}
out = {}
for tag, (ra, dec) in STARS.items():
    c = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=0.01, catalog="TIC")
    d = c.to_pandas()
    print(tag, "n", len(d), list(d.columns)[:30])
    cols = [x for x in ("ID", "Tmag", "ra", "dec", "GAIA", "GAIA_DR3", "Teff", "logg", "MHF", "dist") if x in d.columns]
    print(d[cols].head(10).to_string())
    good = d[(d.ra - ra).abs() < 0.005].copy()
    out[tag] = good[cols].to_dict("records") if len(d) else []
    if len(d):
        best = d.iloc[(abs(d.ra - ra) + abs(d.dec - dec)).argmin()]
        out[tag + "_best"] = {k: (float(best[k]) if k != "ID" else int(best[k])) for k in cols if k not in ("GAIA", "GAIA_DR3")}
        print("best:", out[tag + "_best"])
json.dump(out, open("giant_tic.json", "w"), indent=1, default=str)
