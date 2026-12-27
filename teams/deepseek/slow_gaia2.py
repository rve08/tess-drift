"""62-ds-b: smaller Gaia DR4 queries (eclipsing table, NSS orbit, source) with retry."""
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
s = pd.read_csv(TEAM / "slow_sample83.csv")
ids = ",".join(str(int(x)) for x in s.gaia_dr4)


def q(sql, name, tries=12):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 30:
        try:
            return pd.read_csv(dest)
        except Exception:
            pass
    for k in range(tries):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                          "QUERY": sql}, timeout=(20, 180))
            if r.status_code == 200 and len(r.text) > 20 and not r.text.lstrip().startswith("<"):
                dest.write_text(r.text, encoding="utf-8")
                d = pd.read_csv(io.StringIO(r.text))
                print(name, "OK", d.shape, flush=True)
                return d
            print("retry", name, r.status_code, flush=True)
        except Exception as e:  # noqa: BLE001
            print("retry", name, repr(e)[:100], flush=True)
        time.sleep(5 + 3 * k)
    print("FAILED", name, flush=True)
    return pd.DataFrame()


def main():
    e = q(f"SELECT source_id,frequency,frequency_error,derived_primary_ecl_phase,"
          f"derived_primary_ecl_duration,derived_primary_ecl_depth,"
          f"derived_secondary_ecl_phase,derived_secondary_ecl_duration,derived_secondary_ecl_depth,"
          f"global_ranking,classification_score,reference_time,model_type "
          f"FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})", "dr4_eclipsing.csv")
    o = q(f"SELECT source_id,solution_type,subtype,period,period_error,eccentricity,"
          f"arg_periastron,inclination,pos_ascending_node,semi_major_axis,t_periastron,"
          f"significance,gof FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
          "dr4_nss_orbit.csv")
    g = q(f"SELECT source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,radial_velocity,"
          f"rv_nb_transits,phot_variable_flag,phot_variable_best_class,phot_variable_score,"
          f"non_single_star,astrometric_excess_noise,teff,logg,mh,distance_gspphot,ag "
          f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "dr4_source_small.csv")
    print("done", len(e), len(o), len(g))


if __name__ == "__main__":
    main()
