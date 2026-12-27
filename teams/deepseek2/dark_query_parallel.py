import concurrent.futures as cf
import io
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "darkdisc"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
NC = ("source_id", "period", "period_error", "inclination", "inclination_error",
      "eccentricity", "semi_major_axis", "significance", "gof", "t_periastron",
      "arg_periastron", "pos_ascending_node", "ra", "dec", "solution_type")
SC = ("phot_g_mean_mag", "phot_g_mean_flux", "phot_g_mean_flux_error", "phot_g_n_obs",
      "phot_variable_flag", "phot_variable_best_class", "phot_variable_score",
      "radial_velocity", "radial_velocity_error", "rv_nb_transits", "ruwe",
      "astrometric_excess_noise", "parallax", "parallax_error", "teff", "logg", "bp_rp")
COLS_N = ",".join("n." + c for c in NC)
COLS_S = ",".join("s." + c for c in SC)


def get(ra0):
    f = OUT / f"strip_{ra0:03d}.csv"
    if f.exists():
        return ra0, pd.read_csv(f)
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
                d = pd.read_csv(io.StringIO(r.text))
                d.to_csv(f, index=False)
                return ra0, d
        except Exception:
            pass
        time.sleep(2 + k)
    return ra0, None


if __name__ == "__main__":
    need = [x for x in range(0, 360, 15) if not (OUT / f"strip_{x:03d}.csv").exists()]
    print("need", need, flush=True)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(get, x) for x in need]
        for fut in cf.as_completed(futs):
            a, d = fut.result()
            print("done", a, 0 if d is None else len(d), flush=True)
    ds = []
    for x in range(0, 360, 15):
        f = OUT / f"strip_{x:03d}.csv"
        if f.exists():
            ds.append(pd.read_csv(f))
    if ds:
        all = pd.concat(ds, ignore_index=True)
        all.to_csv(OUT / "dark_nss.csv", index=False)
        print("TOTAL", len(all))
