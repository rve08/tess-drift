"""Build the target table with correct Gaia DR4 ids and fetch missing metadata."""
import io
import pathlib
import time

import pandas as pd
import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "new_hidden"
G = OUT / "gaia"
U = "https://gea.esac.esa.int/tap-server/tap/sync"

tic = pd.read_csv(OUT / "tic_info.csv", dtype={"GAIA": str, "ID": str})
resolved = {"152177726": "5383865857729655168", "373241833": "3294261566964506112"}
tic["gaia_id"] = tic.apply(lambda r: resolved.get(r.ID, r.GAIA), axis=1)
tic["tic_gaia_id"] = tic.GAIA
v = pd.read_csv(G / "vari_eclipsing_binary.csv", dtype={"source_id": str})
vmap = v.set_index("source_id").to_dict("index")
for col in ["frequency", "frequency_error", "reference_time", "frequency", "geom_model_gaussian1_phase",
            "geom_model_gaussian1_depth", "geom_model_gaussian2_phase", "geom_model_gaussian2_depth"]:
    tic[col] = [vmap.get(g, {}).get(col, float("nan")) for g in tic.gaia_id]
tic["P_in"] = 1.0 / tic["frequency"]
print(tic[["ID", "gaia_id", "P_in", "frequency", "reference_time"]].to_string(index=False))

# fetch missing metadata for the two resolved sources
extra_ids = ",".join(resolved.values())
missing_queries = {
    "gaia_source_extra.csv": f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({extra_ids})",
    "vari_extra.csv": f"SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({extra_ids})",
    "nss_two_extra.csv": f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({extra_ids})",
    "nss_nls_extra.csv": f"SELECT * FROM gaiadr4.nss_non_linear_spectro WHERE source_id IN ({extra_ids})",
    "nss_acc_extra.csv": f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({extra_ids})",
    "nss_mass_extra.csv": f"SELECT * FROM gaiadr4.nss_masses WHERE source_id IN ({extra_ids})",
}
for name, sql in missing_queries.items():
    dest = G / name
    if dest.exists() and dest.stat().st_size > 20:
        continue
    for k in range(6):
        try:
            r = requests.get(U, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                         "QUERY": sql}, timeout=180)
            print(name, r.status_code, len(r.text), flush=True)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                dest.write_text(r.text, encoding="utf-8")
                break
            time.sleep(6 * (k + 1))
        except Exception as e:
            print("retry", name, repr(e)[:120], flush=True)
            time.sleep(6 * (k + 1))

# show the extra rows
for name in missing_queries:
    p = G / name
    if p.exists() and p.stat().st_size > 20:
        d = pd.read_csv(p)
        print("\n==", name, len(d), list(d.columns)[:12])
        if len(d):
            print(d.iloc[:, :10].to_string(index=False, max_colwidth=40))

tic.to_csv(OUT / "targets.csv", index=False)
print("wrote targets.csv")
