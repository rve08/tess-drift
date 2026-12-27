import sys, time
import pandas as pd, numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.mast import Catalogs

s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False)
tm = pd.read_csv("teams/deepseek/cache/odd_slow/tic_match.csv")
for tic in [258973039, 121310961, 76764109]:
    r = s[s.tic == tic].iloc[0]
    m = tm[tm.source_id == r.source_id]
    print("=== TIC", tic, "sample ra,dec", r.ra, r.dec, "Tmag", r.Tmag,
          "ticmatch", m[["tic_ra", "tic_dec", "dstArcSec", "n_cand"]].to_dict("records"))
    c = SkyCoord(float(r.ra), float(r.dec), unit="deg")
    t = Catalogs.query_region(c, radius=0.02 * u.deg, catalog="TIC").to_pandas()
    t["sep_arcsec"] = np.degrees(np.arccos(np.clip(
        np.sin(np.radians(float(r.dec))) * np.sin(np.radians(t["dec"].astype(float))) +
        np.cos(np.radians(float(r.dec))) * np.cos(np.radians(t["dec"].astype(float))) *
        np.cos(np.radians(t["ra"].astype(float) - float(r.ra))), -1, 1))) * 3600
    print(t.sort_values("sep_arcsec")[["ID", "GAIA", "Tmag", "sep_arcsec", "ra", "dec", "Teff", "rad"]].head(10).to_string())
