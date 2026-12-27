"""Gaia DR4 source ids, NSS info and per-visit RVS for the ten other planet stars."""
from __future__ import annotations

import io
import json
import pathlib
import time
import zipfile

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATA = "https://gea.esac.esa.int/data-server/data"

TICS = [274182408, 396170777, 56023695, 61656788, 252497283,
        196989952, 343127696, 64366964, 286310830, 399127035]


def tap(sql, name, timeout=(30, 600)):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 0:
        print("cached", name, flush=True)
        return pd.read_csv(dest)
    last = ""
    for attempt in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql}, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}"
                time.sleep(10 * (attempt + 1)); continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            d = pd.read_csv(dest)
            print(name, len(d), "rows", flush=True)
            return d
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:200]
            print("tap retry", name, last, flush=True)
            time.sleep(8 * (attempt + 1))
    raise RuntimeError(f"TAP failed {name}: {last}")


def main():
    info = json.loads((TEAM / "cache" / "other_planets" / "info.json").read_text())
    frames = []
    for tic in TICS:
        ra, dec = float(info[str(tic)]["ra"]), float(info[str(tic)]["dec"])
        sql = (
            "SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
            "parallax, parallax_error, ruwe, radial_velocity, radial_velocity_error, rv_nb_transits, "
            "teff, logg, rvs_spec_sig_to_noise, has_systemic_rv, phot_variable_flag "
            "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
            f"CIRCLE('ICRS',{ra},{dec},0.002)) ORDER BY phot_g_mean_mag"
        )
        d = tap(sql, f"cone_{tic}.csv")
        d["tic"] = tic
        d["sep_arcsec"] = (np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec)) * 3600
        print("==", tic, "sources", len(d), flush=True)
        print(d[["source_id", "phot_g_mean_mag", "parallax", "ruwe", "radial_velocity",
                 "rv_nb_transits", "sep_arcsec"]].head(8).to_string(index=False), flush=True)
        frames.append(d)
    allc = pd.concat(frames, ignore_index=True)
    allc.to_csv(OUT / "cone_all.csv", index=False)
    best = allc.sort_values("sep_arcsec").groupby("tic").head(1)
    best.to_csv(OUT / "best_source.csv", index=False)
    ids = ",".join(str(int(x)) for x in best.source_id)
    print("ids", ids, flush=True)

    for tab in ["nss_two_body_orbit", "nss_non_linear_spectro", "nss_acceleration_astro",
                "nss_masses", "nss_multiple_orbits", "rvs_two_body_orbit"]:
        try:
            d = tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})", f"{tab}.csv")
            if len(d):
                print("==", tab, len(d), flush=True)
                keep = [c for c in d.columns if any(q in c.lower() for q in
                        ["source_id", "solution_type", "subtype", "period", "eccentricity",
                         "inclination", "semi_amplitude_primary", "center_of_mass", "m1", "m2",
                         "fluxratio", "significance"])]
                print(d[keep].to_string()[:3000], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("ERR", tab, repr(exc)[:200], flush=True)

    b = pd.read_csv(OUT / "best_source.csv")
    for kind in ("SINGLE", "DOUBLE"):
        for _, r in b.iterrows():
            tic = int(r.tic); sid = int(r.source_id)
            dest = OUT / f"{tic}_RVS_{kind}.csv"
            if dest.exists() and dest.stat().st_size > 500:
                print("cached", dest.name, flush=True)
                continue
            params = {"ID": str(sid), "RELEASE": "Gaia DR4",
                      "RETRIEVAL_TYPE": f"EPOCH_PARAMETERS_RVS_{kind}",
                      "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
            for attempt in range(3):
                try:
                    rr = requests.get(DATA, params=params, timeout=(30, 600))
                    print("rvs", kind, tic, rr.status_code, len(rr.content), rr.content[:40], flush=True)
                    if rr.ok and rr.content[:2] == b"PK":
                        z = zipfile.ZipFile(io.BytesIO(rr.content))
                        csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                        if csvs:
                            dest.write_bytes(z.read(csvs[0])); break
                    elif rr.ok and rr.content[:20].startswith(b"solution_id"):
                        dest.write_bytes(rr.content); break
                except Exception as exc:  # noqa: BLE001
                    print("rvs retry", tic, repr(exc)[:120], flush=True)
                time.sleep(5 * (attempt + 1))
            if dest.exists():
                try:
                    dd = pd.read_csv(dest)
                    print("rvs", kind, tic, dd.shape, list(dd.columns)[:6], flush=True)
                except Exception as exc:  # noqa: BLE001
                    print("rvs read", tic, repr(exc)[:120], flush=True)


if __name__ == "__main__":
    main()
