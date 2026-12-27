"""58-ds2-a: TIC info + Gaia DR4 NSS orbit rows for the three claimed triple eclipsers."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests
from astroquery.mast import Catalogs

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TICS = ["421256472", "270848701", "353151196"]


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
    info = {}
    for tic in TICS:
        c = Catalogs.query_criteria(catalog="TIC", ID=tic, pagesize=10).to_pandas()
        r = c.iloc[0]
        keys = ["ID", "ra", "dec", "Tmag", "GAIA", "TWOMASS", "TYC", "Vmag", "Bmag",
                "Teff", "logg", "rad", "mass", "d", "plx", "e_plx", "contratio",
                "numcont", "TESSmag", "HIP", "HD"]
        info[tic] = {k: (None if k not in r else (r[k].item() if hasattr(r[k], "item") else r[k]))
                     for k in keys}
        print(tic, info[tic], flush=True)
    (OUT / "tic_info.json").write_text(json.dumps(info, indent=1, default=str))
    ids = ",".join(str(int(info[t]["GAIA"])) for t in TICS)
    print("gaia ids", ids)
    try:
        cols = tap("SELECT column_name, description, unit FROM TAP_SCHEMA.columns "
                   "WHERE table_name='gaiadr4.nss_two_body_orbit'", "nss_columns.csv")
        print(cols.to_string())
    except Exception as exc:  # noqa: BLE001
        print("schema query failed", repr(exc)[:200])
    d = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})", "nss_orbit.csv")
    print(d.shape)
    if len(d):
        pd.set_option("display.max_columns", None)
        pd.set_option("display.width", 400)
        print(d.T.to_string())
    # source rows
    s = tap("SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
            "parallax, parallax_error, ruwe, radial_velocity, radial_velocity_error, "
            "rv_nb_transits, teff, logg, phot_variable_flag, phot_variable_best_class, "
            "phot_variable_score, phot_g_n_obs, non_single_star, ipd_frac_multi_peak "
            f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source.csv")
    print(s.T.to_string())


if __name__ == "__main__":
    main()
