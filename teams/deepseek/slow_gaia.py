"""62-ds-b: Gaia DR4 source/orbit/eclipsing lookups for the 83 slow eclipsers (retrying TAP)."""
from __future__ import annotations

import io
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "slow_gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
sample = pd.read_csv(TEAM / "slow_sample83.csv")
ids = ",".join(str(int(x)) for x in sample.gaia_dr4)


def query(sql, name, tries=8):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 30:
        return pd.read_csv(dest)
    last = ""
    for k in range(tries):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                          "QUERY": sql}, timeout=(30, 300))
            if r.status_code == 200 and r.text.lstrip().startswith(("source_id", "solution_id", "table_name", "column_name")):
                dest.write_text(r.text, encoding="utf-8")
                d = pd.read_csv(io.StringIO(r.text))
                print(name, r.status_code, d.shape, flush=True)
                return d
            last = f"HTTP {r.status_code}: {r.text[:160]}"
            print("retry", name, last[:200], flush=True)
        except Exception as e:  # noqa: BLE001
            last = repr(e)[:200]
            print("retry", name, last, flush=True)
        time.sleep(min(60, 8 * (k + 1)))
    print("FAILED", name, last, flush=True)
    return pd.DataFrame()


def main():
    # source rows
    query(f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe,"
          f"radial_velocity,rv_nb_transits,phot_variable_flag,phot_variable_best_class,"
          f"phot_variable_score,non_single_star,astrometric_excess_noise,astrometric_excess_noise_sig,"
          f"teff,logg,mh,distance_gspphot,ag,ipd_frac_multi_peak "
          f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source.csv")
    # orbit rows
    query(f"SELECT source_id,solution_type,subtype,period,period_error,t_periastron,"
          f"eccentricity,inclination,arg_periastron,pos_ascending_node,semi_major_axis,"
          f"significance,gof,flags FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
          "nss_orbit.csv")
    # Gaia DR4 eclipsing table: first list matching tables
    tabs = query("SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%eclips%' "
                 "OR table_name LIKE 'gaiadr4.%vari%' ORDER BY table_name", "vari_tables.csv")
    if len(tabs) and "table_name" in tabs:
        # try the eclipsing binary table
        for tab in tabs.table_name:
            if "eclips" in tab:
                t = query(f"SELECT * FROM {tab} WHERE source_id IN ({ids})", "ecl_" + tab.split(".")[-1] + ".csv", tries=2)
                print("table", tab, len(t))


if __name__ == "__main__":
    main()
