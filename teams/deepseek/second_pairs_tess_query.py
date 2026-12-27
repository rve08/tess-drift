"""Query MAST CAOM timeseries products for the 28 second-pairs targets."""
from __future__ import annotations

import concurrent.futures as cf
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
URL = "https://mast.stsci.edu/api/v0/invoke"


def query(tic: int):
    req = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "pagesize": 3000,
        "params": {
            "columns": "provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL,obs_id,obs_collection",
            "filters": [
                {"paramName": "target_name", "values": [str(tic)]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
            ],
        },
    }
    last = None
    for k in range(5):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            j = r.json()
            (CACHE / f"products_{tic}.json").write_text(json.dumps(j), encoding="utf-8")
            return tic, len(j.get("data", [])), None
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (k + 1))
    return tic, 0, repr(last)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    tics = pd.read_csv(TEAM / "second_pairs_targets.csv").tic.astype(int).tolist()
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        for tic, n, err in ex.map(query, tics):
            print(tic, n, err, flush=True)
    rows = []
    for tic in tics:
        p = CACHE / f"products_{tic}.json"
        if not p.exists():
            continue
        j = json.loads(p.read_text())
        for x in j.get("data", []):
            prov = x.get("provenance_name")
            u = str(x.get("dataURL", ""))
            if prov not in ("SPOC", "TESS-SPOC", "QLP"):
                continue
            if not u.endswith(".fits") or "dvt" in u or "fast" in u:
                continue
            rows.append({
                "tic": int(tic), "provenance": prov,
                "sector": int(x.get("sequence_number") or 0),
                "exptime": float(x.get("t_exptime") or 0),
                "tmin": float(x.get("t_min") or 0), "tmax": float(x.get("t_max") or 0),
                "dataURL": u, "filename": u.split("/")[-1], "obs_id": x.get("obs_id"),
            })
    d = pd.DataFrame(rows).drop_duplicates(subset=["tic", "provenance", "sector", "filename"])
    d.to_csv(CACHE / "tess_products_summary.csv", index=False)
    if len(d):
        print(d.groupby(["tic", "provenance"]).size().unstack(fill_value=0).to_string())
        print(d.groupby(["provenance", "exptime"]).size().to_string())


if __name__ == "__main__":
    main()
