"""57-ds3-a: own Gaia DR4 source / variability / neighbour queries for TIC 66033395."""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SID = 3085054603332984064
RA, DEC = 114.79744120531892, -1.8714502105018038


def tap(sql, name, force=False):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20 and not force:
        print("cached", name, flush=True)
        return pd.read_csv(dest)
    last = None
    for attempt in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql},
                             timeout=(30, 600))
            print(name, r.status_code, len(r.text), flush=True)
            if r.status_code in (429, 500, 502, 503, 504) or r.text[:200].startswith("<"):
                print(r.text[:200], flush=True)
                time.sleep(8 * (attempt + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            d = pd.read_csv(dest)
            print(name, d.shape, flush=True)
            return d
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:200]
            print("retry", name, last, flush=True)
            time.sleep(6 * (attempt + 1))
    raise RuntimeError("TAP failed " + name)


def main():
    # tables whose names mention variability
    try:
        t = tap("SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%vari%'", "tables_vari.csv", force=True)
        print(t.to_string(), flush=True)
    except Exception as exc:
        print("tables err", repr(exc)[:200], flush=True)

    d = tap(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id = {SID}", "gaia_source.csv")
    print(d.T.to_string()[:2500], flush=True)

    for tab in ["vari_summary", "vari_eclipsing_binary", "vari_rotation_modulation",
                "nss_two_body_orbit", "nss_acceleration_astro", "nss_non_linear_spectro",
                "nss_masses", "nss_multiple_orbits", "rvs_two_body_orbit"]:
        try:
            x = tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id = {SID}", tab + ".csv")
            print("====", tab, len(x), flush=True)
            if len(x):
                print(x.T.to_string()[:3000], flush=True)
        except Exception as exc:
            print("ERR", tab, repr(exc)[:200], flush=True)

    # neighbours within 2 arcmin (own list)
    try:
        n = tap("SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
                "parallax, parallax_error, ruwe, phot_variable_flag, teff, logg, radial_velocity "
                "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
                f"CIRCLE('ICRS', {RA}, {DEC}, 0.0333)) ORDER BY phot_g_mean_mag", "neighbours_2arcmin.csv")
        n["sep_arcsec"] = np.hypot((n.ra - RA) * np.cos(np.radians(DEC)), n.dec - DEC) * 3600
        n.to_csv(OUT / "neighbours_2arcmin_sep.csv", index=False)
        print(n[["source_id", "sep_arcsec", "phot_g_mean_mag", "phot_bp_mean_mag",
                 "phot_rp_mean_mag", "ruwe", "phot_variable_flag"]].head(15).to_string(), flush=True)
    except Exception as exc:
        print("neighbours err", repr(exc)[:200], flush=True)


if __name__ == "__main__":
    main()
