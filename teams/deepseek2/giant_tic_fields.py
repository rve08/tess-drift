from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
import pandas as pd

pd.set_option("display.max_columns", 500)
pd.set_option("display.width", 400)

for tag, (ra, dec) in {"C": (117.097641, -34.384836), "W": (106.204469, -7.849172)}.items():
    c = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=0.01, catalog="TIC")
    d = c.to_pandas()
    d = d[d.GAIA.astype("Int64") == {"C": 5593826360487373696, "W": 3051609624280753664}[tag]]
    print("=" * 10, tag, len(d))
    r = d.iloc[0]
    keys = [k for k in d.columns if any(s in k.lower() for s in
            ("teff", "logg", "rad", "lum", "mass", "dist", "plx", "pm", "tmag", "gaia", "gaia_", "contrat"))]
    for k in keys:
        print(k, "=", r[k])
