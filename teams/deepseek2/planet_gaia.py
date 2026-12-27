"""Find the Gaia DR4 source ids of the six planet-claim stars and their NSS/RVS info."""
from __future__ import annotations

import io
import json
import pathlib
import sys
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATA = "https://gea.esac.esa.int/data-server/data"

COORDS = {
    82893635: (124.946683, -47.925308),
    123951716: (103.614962, -9.836557),
    139699256: (322.427402, -50.342173),
    158330804: (163.180284, -37.099197),
    253270207: (195.781100, -54.840258),
    457579488: (217.817577, -47.987450),
}


def tap(sql, name, timeout=(30, 600)):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 0:
        print("cached", name, dest.stat().st_size, flush=True)
        return pd.read_csv(dest)
    last = ""
    for attempt in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql},
                             timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}"
                print("tap busy", last, flush=True)
                time.sleep(10 * (attempt + 1))
                continue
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
    frames = []
    for tic, (ra, dec) in COORDS.items():
        sql = (
            "SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
            "parallax, parallax_error, ruwe, radial_velocity, radial_velocity_error, rv_nb_transits, "
            "teff, logg, rvs_spec_sig_to_noise, has_systemic_rv, "
            "phot_variable_flag "
            "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
            f"CIRCLE('ICRS',{ra},{dec},0.002)) ORDER BY phot_g_mean_mag"
        )
        d = tap(sql, f"cone_{tic}.csv")
        d["tic"] = tic
        d["sep_arcsec"] = (
            ((d.ra - ra) * __import__("numpy").cos(__import__("numpy").radians(dec))) ** 2
            + (d.dec - dec) ** 2
        ) ** 0.5 * 3600
        print("==", tic, "sources", len(d), flush=True)
        print(d[["source_id", "ra", "dec", "phot_g_mean_mag", "parallax", "ruwe", "radial_velocity",
                 "rv_nb_transits", "sep_arcsec"]].to_string(index=False), flush=True)
        frames.append(d)
    allc = pd.concat(frames, ignore_index=True)
    allc.to_csv(OUT / "cone_all.csv", index=False)

    # choose closest bright source per tic (within 5 arcsec)
    best = allc.sort_values("sep_arcsec").groupby("tic").head(1)
    best.to_csv(OUT / "best_source.csv", index=False)
    ids = ",".join(str(int(x)) for x in best.source_id)
    print("ids", ids, flush=True)

    for tab in ["nss_two_body_orbit", "nss_non_linear_spectro", "nss_acceleration_astro",
                "nss_masses", "rvs_two_body_orbit"]:
        try:
            d = tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})",
                    f"{tab}.csv")
            if len(d):
                print("==", tab, len(d), flush=True)
                print(d.T.to_string()[:3000], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("ERR", tab, repr(exc)[:200], flush=True)

    # per-visit RVS
    b = pd.read_csv(OUT / "best_source.csv")
    for _, r in b.iterrows():
        tic = int(r.tic)
        sid = int(r.source_id)
        dest = OUT / f"{tic}_RVS_SINGLE.csv"
        if dest.exists() and dest.stat().st_size > 1000:
            print("cached", dest.name, flush=True)
            continue
        params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_SINGLE",
                  "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
        for attempt in range(4):
            try:
                rr = requests.get(DATA, params=params, timeout=(30, 600))
                print("rvs", tic, rr.status_code, len(rr.content), rr.content[:40], flush=True)
                if rr.ok and rr.content[:2] == b"PK":
                    z = zipfile.ZipFile(io.BytesIO(rr.content))
                    csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                    if csvs:
                        dest.write_bytes(z.read(csvs[0]))
                        break
                elif rr.ok and rr.content[:20].startswith(b"solution_id"):
                    dest.write_bytes(rr.content)
                    break
            except Exception as exc:  # noqa: BLE001
                print("rvs retry", tic, repr(exc)[:120], flush=True)
            time.sleep(6 * (attempt + 1))
        if dest.exists():
            dd = pd.read_csv(dest)
            print("rvs", tic, dd.shape, "valid", dd.rv_validity_flag.sum(), flush=True)


if __name__ == "__main__":
    main()
