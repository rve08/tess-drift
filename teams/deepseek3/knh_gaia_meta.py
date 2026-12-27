"""Gaia DR4 metadata for the eight kill-next-hidden targets; resolve ids if needed."""
from __future__ import annotations

import io
import math
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
OUT = CACHE / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
tic = pd.read_csv(CACHE / "tic_info.csv", dtype={"GAIA": str, "ID": str})


def q(sql, tries=6):
    for k in range(tries):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                           "FORMAT": "csv", "QUERY": sql},
                             timeout=(30, 240))
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                if "," in r.text.splitlines()[0]:
                    return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})
                return pd.DataFrame()
        except Exception as e:
            print("retry", repr(e)[:100], flush=True)
        time.sleep(6 * (k + 1))
    return None


ids0 = ",".join(tic.GAIA)
gs = q(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids0})")
print("gaia_source rows", len(gs))
have = set(gs.source_id) if len(gs) else set()
resolved = {}
for _, r in tic.iterrows():
    if r.GAIA in have:
        resolved[r.ID] = r.GAIA
        continue
    print("missing in DR4:", r.ID, r.GAIA, "-> cone search", flush=True)
    sql = ("SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,"
           "parallax,pmra,pmdec,ruwe FROM gaiadr4.gaia_source "
           f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},0.03))=1")
    d = q(sql)
    if d is None or len(d) == 0:
        print("  no cone result", flush=True)
        continue
    d["sep"] = [math.hypot((a - r.ra) * math.cos(math.radians(r.dec)), b - r.dec) * 3600
                for a, b in zip(d.ra, d.dec)]
    d = d.sort_values("sep")
    print(d.head(5).to_string(index=False), flush=True)
    resolved[r.ID] = d.iloc[0].source_id
    # pull full gaia_source row for the resolved id
    x = q(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={d.iloc[0].source_id}")
    if x is not None and len(x):
        gs = pd.concat([gs, x], ignore_index=True)

tic["gaia_id"] = [resolved.get(i, g) for i, g in zip(tic.ID, tic.GAIA)]
print(tic[["ID", "GAIA", "gaia_id"]].to_string(index=False))
ids = ",".join(tic.gaia_id.dropna().astype(str))
if len(gs) == 0:
    gs = q(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})")
gs.to_csv(OUT / "gaia_source.csv", index=False)

for tab in ["vari_eclipsing_binary", "nss_two_body_orbit", "nss_non_linear_spectro",
            "nss_acceleration_astro", "nss_masses"]:
    d = q(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})")
    print(tab, 0 if d is None else len(d), flush=True)
    if d is not None:
        d.to_csv(OUT / f"{tab}.csv", index=False)

# merge vari frequencies into targets
v = pd.read_csv(OUT / "vari_eclipsing_binary.csv", dtype={"source_id": str})
vm = v.set_index("source_id").to_dict("index")
for col in ["frequency", "frequency_error", "reference_time", "geom_model_gaussian1_phase",
            "geom_model_gaussian1_depth", "geom_model_gaussian2_phase", "geom_model_gaussian2_depth"]:
    tic[col] = [vm.get(str(g), {}).get(col, float("nan")) for g in tic.gaia_id]
tic["P_in"] = 1.0 / tic["frequency"]
tic.to_csv(CACHE / "targets.csv", index=False)
print(tic[["ID", "gaia_id", "P_in", "Tmag"]].to_string(index=False))
