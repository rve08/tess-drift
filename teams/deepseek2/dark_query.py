import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "darkdisc"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
COLS_N = ",".join("n." + c for c in (
    "source_id", "period", "period_error", "inclination", "inclination_error",
    "eccentricity", "semi_major_axis", "significance", "gof", "t_periastron",
    "arg_periastron", "pos_ascending_node", "ra", "dec", "solution_type"))
COLS_S = ",".join("s." + c for c in (
    "phot_g_mean_mag", "phot_g_mean_flux", "phot_g_mean_flux_error", "phot_g_n_obs",
    "phot_variable_flag", "phot_variable_best_class", "phot_variable_score",
    "radial_velocity", "radial_velocity_error", "rv_nb_transits", "ruwe",
    "astrometric_excess_noise", "parallax", "parallax_error", "teff", "logg", "bp_rp"))
allrows = []
for ra0 in range(0, 360, 15):
    ra1 = ra0 + 15
    sql = (f"SELECT {COLS_N},{COLS_S} FROM gaiadr4.nss_two_body_orbit AS n "
           f"JOIN gaiadr4.gaia_source AS s ON n.source_id=s.source_id "
           f"WHERE n.solution_type='Orbital' AND n.inclination BETWEEN 80 AND 100 "
           f"AND n.period BETWEEN 100 AND 2000 AND n.ra BETWEEN {ra0} AND {ra1} "
           f"AND s.phot_g_mean_mag < 14.5")
    for k in range(8):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                           "FORMAT": "csv", "QUERY": sql}, timeout=90)
            if r.status_code == 200 and r.text.startswith("source_id"):
                break
        except Exception:
            pass
        time.sleep(3 + k)
    else:
        print("FAILED strip", ra0, r.status_code, len(r.text), flush=True)
        continue
    import io
    d = pd.read_csv(io.StringIO(r.text))
    allrows.append(d)
    print("strip", ra0, ra1, len(d), flush=True)
    allrows[-1].to_csv(OUT / f"strip_{ra0:03d}.csv", index=False)
df = pd.concat(allrows, ignore_index=True)
df.to_csv(OUT / "dark_nss.csv", index=False)
print("TOTAL", len(df))
