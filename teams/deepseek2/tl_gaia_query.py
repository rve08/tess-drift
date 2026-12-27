"""Gaia DR4 NSS / source info for the three three-leads stars."""
from __future__ import annotations

import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "three_leads" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = {66033395: 3085054603332984064, 19492883: 5631083041417681920,
       356318101: 4567467856946514816}


def tap(sql, name):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 0:
        print("cached", name, flush=True)
        return pd.read_csv(dest)
    for attempt in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql}, timeout=(30, 600))
            if r.status_code in (429, 500, 502, 503, 504):
                print("busy", r.status_code, flush=True)
                time.sleep(10 * (attempt + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            d = pd.read_csv(dest)
            print(name, d.shape, flush=True)
            return d
        except Exception as exc:  # noqa: BLE001
            print("retry", name, repr(exc)[:200], flush=True)
            time.sleep(8 * (attempt + 1))
    raise RuntimeError("TAP failed " + name)


def main():
    ids = ",".join(str(x) for x in IDS.values())
    d = tap("SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
            "parallax, parallax_error, ruwe, radial_velocity, radial_velocity_error, rv_nb_transits, "
            "teff, logg, phot_variable_flag, has_systemic_rv "
            f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source.csv")
    print(d.to_string())
    for tab in ["nss_two_body_orbit", "nss_acceleration_astro", "nss_non_linear_spectro",
                "nss_masses", "nss_multiple_orbits", "rvs_two_body_orbit"]:
        try:
            x = tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})", tab + ".csv")
            if len(x):
                print("====", tab, len(x), flush=True)
                print(x.T.to_string()[:2500], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("ERR", tab, repr(exc)[:200], flush=True)


if __name__ == "__main__":
    main()
