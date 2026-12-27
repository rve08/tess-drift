import pathlib
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "gaia"
L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
ids = ",".join(L["gaia_dr4"].astype(str).unique())
sql = ("SELECT source_id, ra, dec, parallax, parallax_error, phot_g_mean_mag, bp_rp, teff, logg, "
       "radial_velocity, radial_velocity_error, rv_nb_transits, ruwe, astrometric_excess_noise "
       f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})")
for k in range(3):
    r = requests.get("https://gea.esac.esa.int/tap-server/tap/sync",
                     params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                     timeout=(30, 300))
    print(r.status_code, len(r.text), r.text[:100].replace("\n", " "))
    if r.ok and r.text.startswith("source_id"):
        (OUT / "gaia_source_89.csv").write_text(r.text, encoding="utf-8")
        break
