"""58-ds2-b fakes: Gaia DR4 orbit rows for claude2's 175 FAR stars."""
from __future__ import annotations

import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
COLS = ("source_id, solution_type, subtype, period, period_error, t_periastron, "
        "t_periastron_error, eccentricity, eccentricity_error, inclination, inclination_error, "
        "arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, "
        "correlations, significance, gof, bic, flags, semi_major_axis, semi_major_axis_error, "
        "phot_g_n_obs, phot_g_n_good_obs")

far = pd.read_csv(OUT / "far_ids.csv")
ids = far.gaia_dr4.astype("int64").astype(str).tolist()
parts = []
for k in range(0, len(ids), 120):
    name = f"nss_far_{k//120:02d}.csv"
    f = OUT / name
    if not (f.exists() and f.stat().st_size > 10):
        for attempt in range(10):
            try:
                r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                              "QUERY": "SELECT " + COLS + " FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (" + ",".join(ids[k:k+120]) + ")"},
                                 timeout=(60, 600))
                if r.status_code == 200:
                    f.write_text(r.text, encoding="utf-8")
                    print("got", name, f.stat().st_size, flush=True)
                    break
                print("busy", r.status_code, flush=True)
                time.sleep(10 * (attempt + 1))
            except Exception as exc:  # noqa: BLE001
                print("retry", repr(exc)[:120], flush=True)
                time.sleep(8 * (attempt + 1))
    if f.exists():
        parts.append(pd.read_csv(f))
if parts:
    d = pd.concat(parts, ignore_index=True)
    d.to_csv(OUT / "nss_far_all.csv", index=False)
    print("far orbits", d.shape, d.solution_type.value_counts().to_dict())
