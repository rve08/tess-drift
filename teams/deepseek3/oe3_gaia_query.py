"""63-ds3-a: own Gaia DR4 source/orbit/eclipsing-binary/neighbour query for seven dip targets."""
from __future__ import annotations

import io
import pathlib
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "seven_dips" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = {
    "441738417": 1655316649698547456,
    "170185718": 2071793203160079488,
    "387107961": 6439558201924841600,
    "176615103": 3218288096622787712,
    "187261476": 200346136869087616,
    "430002604": 2179412645344498944,
    "431878376": 5714116987015726464,
}


def q(sql, name, tries=0):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("cached", name, flush=True)
        return pd.read_csv(dest)
    for k in range(6):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql}, timeout=600)
            print(name, r.status_code, len(r.text), flush=True)
            if r.status_code in (429, 500, 502, 503, 504) or r.text[:200].startswith("<"):
                time.sleep(10 * (k + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            return pd.read_csv(dest)
        except Exception as exc:  # noqa: BLE001
            print("retry", name, repr(exc)[:150], flush=True)
            time.sleep(8 * (k + 1))
    raise RuntimeError("TAP failed " + name)


def main():
    ids = ",".join(str(x) for x in IDS.values())
    g = q("SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
          "parallax, parallax_error, ruwe, phot_variable_flag, teff, logg, "
          "radial_velocity, radial_velocity_error, rv_nb_transits "
          f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source.csv")
    g["tic"] = g.source_id.map({v: k for k, v in IDS.items()})
    print(g[["source_id", "tic", "ra", "dec", "phot_g_mean_mag", "ruwe"]].to_string(index=False), flush=True)

    cols = ("source_id, solution_type, subtype, period, period_error, eccentricity, eccentricity_error, "
            "arg_periastron, arg_periastron_error, t_periastron, t_periastron_error, inclination, "
            "inclination_error, significance, gof, semi_amplitude_primary, semi_amplitude_primary_error, "
            "flags, rv_n_obs_primary, rv_n_good_obs_primary, original_solution_types")
    d = q(f"SELECT {cols} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids}) "
          "ORDER BY source_id, solution_type", "nss_all.csv")
    print(d[["source_id", "solution_type", "period", "period_error", "eccentricity",
             "arg_periastron", "t_periastron", "significance"]].to_string(index=False), flush=True)

    for tab in ["nss_multiple_orbits", "nss_acceleration_astro"]:
        try:
            x = q(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})", f"{tab}.csv")
            print(tab, x.shape, flush=True)
        except Exception as exc:
            print("ERR", tab, repr(exc)[:120], flush=True)

    e = q("SELECT source_id, frequency, frequency_error, reference_time, "
          "derived_primary_ecl_phase, derived_primary_ecl_phase_error, "
          "derived_primary_ecl_duration, derived_primary_ecl_depth, "
          "derived_secondary_ecl_phase, derived_secondary_ecl_depth, "
          "derived_secondary_ecl_duration, sample_classification, reduced_chi2, global_ranking "
          f"FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})", "vari_eclipsing_binary.csv")
    print("vari EB rows", len(e), e.to_string()[:2000], flush=True)

    # neighbours within 40 arcsec, own cone per star (small)
    nrows = []
    for tic, sid in IDS.items():
        gr = g[g.source_id == sid].iloc[0]
        sql = ("SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
               "parallax, ruwe, phot_variable_flag "
               "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec), "
               f"CIRCLE('ICRS',{gr.ra},{gr.dec},0.008))")
        try:
            nn = q(sql, f"neighbours_{tic}.csv")
            nn["sep_arcsec"] = np.hypot((nn.ra - gr.ra) * np.cos(np.radians(gr.dec)), nn.dec - gr.dec) * 3600
            nn = nn.sort_values("sep_arcsec")
            nn.to_csv(OUT / f"neighbours_{tic}_sep.csv", index=False)
            print("neigh", tic, len(nn), nn.head(4)[["source_id", "sep_arcsec", "phot_g_mean_mag"]].to_dict("records"), flush=True)
        except Exception as exc:
            print("neigh err", tic, repr(exc)[:120], flush=True)


if __name__ == "__main__":
    main()
