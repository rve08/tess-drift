"""Job 72-ds3-a: TIC, MAST TESS products and Gaia DR4 metadata for TIC 100945834."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "tight_one"
OUT.mkdir(parents=True, exist_ok=True)
TIC = "100945834"
SID = "5710427167727656704"
MAST = "https://mast.stsci.edu/api/v0/invoke"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def post_mast(req, tries=5):
    for k in range(tries):
        try:
            r = requests.post(MAST, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001
            print("MAST retry", repr(exc)[:160], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError("MAST failed")


def tap(sql, name, tries=5):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("cached", name, dest.stat().st_size, flush=True)
        return pd.read_csv(dest)
    for k in range(tries):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                          "QUERY": sql}, timeout=(30, 600))
            print(name, r.status_code, len(r.text), flush=True)
            if r.status_code in (429, 500, 502, 503, 504) or r.text[:200].startswith("<"):
                print(r.text[:180], flush=True)
                time.sleep(8 * (k + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            return pd.read_csv(dest)
        except Exception as exc:  # noqa: BLE001
            print("TAP retry", name, repr(exc)[:160], flush=True)
            time.sleep(6 * (k + 1))
    raise RuntimeError("TAP failed " + name)


def main():
    # TIC row
    if not (OUT / "tic.csv").exists():
        ticreq = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "pagesize": 10,
                  "params": {"columns": ("ID,ra,dec,Tmag,GAIA,Teff,logg,rad,mass,contratio,"
                                         "Vmag,pmRA,pmDEC,plx,e_plx,TYC,TWOMASS,d,lum,BPmag,RPmag"),
                             "filters": [{"paramName": "ID", "values": [int(TIC)]}]}}
        j = post_mast(ticreq)
        (OUT / "tic.json").write_text(json.dumps(j), encoding="utf-8")
        pd.DataFrame(j.get("data", [])).to_csv(OUT / "tic.csv", index=False)
    print("TIC", pd.read_csv(OUT / "tic.csv").to_string(index=False), flush=True)

    # MAST TESS timeseries products
    if not (OUT / "mast_products_all.csv").exists():
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
               "params": {"columns": ("provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,"
                                      "obs_id,obs_collection,target_name,s_ra,s_dec"),
                          "filters": [{"paramName": "target_name", "values": [TIC]},
                                      {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
        j = post_mast(req)
        (OUT / "mast_products.json").write_text(json.dumps(j), encoding="utf-8")
        d = pd.DataFrame(j.get("data", []))
        d.to_csv(OUT / "mast_products_all.csv", index=False)
    d = pd.read_csv(OUT / "mast_products_all.csv")
    print("MAST products", len(d), list(d.columns), flush=True)
    if len(d):
        gcols = [c for c in ["provenance_name", "t_exptime", "exptime"] if c in d.columns]
        print(d.groupby(gcols).size().to_string(), flush=True)
        print(d[[c for c in ["provenance_name", "sequence_number", "t_exptime", "t_min", "t_max", "dataURL"] if c in d.columns]].to_string(max_rows=200), flush=True)

    # Gaia source
    gs = tap(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={SID}", "gaia_source.csv")
    print("Gaia source", gs.shape, flush=True)
    if len(gs):
        print(gs[["source_id", "ra", "dec", "phot_g_mean_mag", "phot_bp_mean_mag",
                  "phot_rp_mean_mag", "parallax", "parallax_error", "ruwe"]].to_string(index=False), flush=True)

    # Gaia DR4 NSS and related tables
    for tab in ["nss_two_body_orbit", "nss_masses", "nss_multiple_orbits",
                "nss_acceleration_astro", "nss_non_linear_spectro",
                "vari_eclipsing_binary", "rvs_two_body_orbit",
                "astrophysical_parameters"]:
        try:
            x = tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={SID}", tab + ".csv")
            print("TABLE", tab, x.shape, list(x.columns)[:12], flush=True)
            if len(x):
                # print non-sensitive orbit metadata columns only; summary to screen
                show = [c for c in ["source_id", "solution_type", "subtype", "period", "period_error",
                                    "eccentricity", "t_periastron", "inclination", "semi_amplitude_primary",
                                    "semi_amplitude_primary_error", "significance", "gof",
                                    "derived_primary_ecl_phase", "derived_primary_ecl_depth"] if c in x.columns]
                print(x[show].to_string(index=False)[:3000], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("TABLE FAILED", tab, repr(exc)[:200], flush=True)

    # neighbours in 1 arcmin using source position from Gaia source table
    if len(gs):
        ra = float(gs.ra.iloc[0]); dec = float(gs.dec.iloc[0])
        sql = ("SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,"
               "parallax,parallax_error,ruwe,phot_variable_flag "
               "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
               f"CIRCLE('ICRS',{ra},{dec},0.0166667)) ORDER BY phot_g_mean_mag")
        try:
            nn = tap(sql, "neighbours_1arcmin.csv")
            nn["sep_arcsec"] = ((nn.ra - ra) * __import__("numpy").cos(__import__("numpy").radians(dec)) * 3600) ** 0
            # overwrite correctly
            import numpy as np
            nn["sep_arcsec"] = np.hypot((nn.ra - ra) * np.cos(np.radians(dec)), nn.dec - dec) * 3600
            nn.to_csv(OUT / "neighbours_1arcmin_sep.csv", index=False)
            print("neighbours", len(nn), nn.head(10)[["source_id", "sep_arcsec", "phot_g_mean_mag", "ruwe"]].to_string(index=False), flush=True)
        except Exception as exc:  # noqa: BLE001
            print("neighbour failed", repr(exc)[:200], flush=True)


if __name__ == "__main__":
    main()
