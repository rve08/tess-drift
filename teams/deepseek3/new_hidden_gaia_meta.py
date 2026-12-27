"""Gaia DR4 catalogue metadata for the eight new targets."""
import json
import pathlib
import time

import pandas as pd
import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
tic = pd.read_csv(pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden" / "tic_info.csv",
                  dtype={"GAIA": str, "ID": str})
ids = ",".join(tic.GAIA)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def query(sql, name):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("exists", name, dest.stat().st_size, flush=True)
        return pd.read_csv(dest)
    for k in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql},
                             timeout=(30, 300))
            print(name, r.status_code, len(r.text), r.text[:100].replace("\n", " "), flush=True)
            if r.status_code == 200 and not r.text.lstrip().startswith("<?xml"):
                dest.write_text(r.text, encoding="utf-8")
                return pd.read_csv(dest)
            time.sleep(5 * (k + 1))
        except Exception as e:
            print("retry", name, repr(e)[:150], flush=True)
            time.sleep(5 * (k + 1))
    print("FAILED", name)
    return None


query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source.csv")
for tab in ["vari_eclipsing_binary", "nss_two_body_orbit", "nss_non_linear_spectro",
            "nss_acceleration_astro", "nss_masses", "nss_multiple_orbits",
            "astrophysical_parameters"]:
    query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})", f"{tab}.csv")

# quick summary of what exists
for f in ["gaia_source.csv", "vari_eclipsing_binary.csv", "nss_two_body_orbit.csv",
          "nss_non_linear_spectro.csv", "nss_acceleration_astro.csv"]:
    p = OUT / f
    if p.exists():
        d = pd.read_csv(p)
        print("\n==", f, len(d), "rows, cols", list(d.columns)[:20])
        if len(d):
            print(d.iloc[:, :12].to_string(index=False, max_colwidth=40))
