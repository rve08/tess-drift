"""63-ds3-a: MAST products for seven dip-kill targets (to identify the sector of each dip)."""
from __future__ import annotations

import json
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "seven_dips"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://mast.stsci.edu/api/v0/invoke"
# tic, dip times, ra, dec from the job and previously published (non-deepseek4) tables
T = [
    ("441738417", [2785.96, 3649.31], 259.09050, 74.10991),
    ("170185718", [3508.62], 298.06383, 37.00159),
    ("387107961", [4201.55, 4202.39], 283.90921, -62.48080),
    ("176615103", [1475.43], 87.54028, -0.61168),
    ("187261476", [2917.72], 72.66405, 40.85792),
    ("430002604", [2843.36], 323.64904, 58.86047),
    ("431878376", [3691.96], 120.20292, -19.55985),
]
dips = {x[0]: x[1] for x in T}


def post(req, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=timeout)
            if r.status_code == 200:
                return r.json()
        except Exception as exc:  # noqa: BLE001
            print("retry", repr(exc)[:120], flush=True)
        time.sleep(3 * (k + 1))
    return {}


def one(row):
    tic, _, ra, dec = row
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5000,
           "params": {"columns": "provenance_name,sequence_number,t_exptime,t_min,t_max,dataURL,obs_id,target_name",
                      "filters": [{"paramName": "target_name", "values": [tic]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    j = post(req)
    rows = []
    for x in j.get("data", []):
        u = str(x.get("dataURL", ""))
        if x.get("provenance_name") in ("SPOC", "TESS-SPOC", "QLP") and u.endswith(".fits"):
            rows.append(dict(tic=tic, provenance=str(x.get("provenance_name")),
                             sector=int(x["sequence_number"]), exptime=float(x.get("t_exptime") or 0),
                             tmin=float(x.get("t_min") or 0), tmax=float(x.get("t_max") or 0),
                             dataURL=u, filename=u.split("/")[-1]))
    d = pd.DataFrame(rows).drop_duplicates(["provenance", "sector", "filename"])
    d.to_csv(OUT / f"products_{tic}.csv", index=False)
    # which sectors cover the dip times (within tmin-0.1 to tmax+0.1)
    cov = []
    for tt in dips[tic]:
        m = d[(d.tmin - 0.15 <= tt) & (d.tmax + 0.15 >= tt)]
        cov.append((tt, sorted(m.sector.unique().tolist())))
    print(tic, "products", len(d), "sectors", sorted(d.sector.unique().tolist())[:60], "dip coverage", cov, flush=True)
    return tic, len(d), cov


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as ex:
        for r in ex.map(one, T):
            print("DONE", r, flush=True)
