import concurrent.futures as cf
import json
import math
import pathlib
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "tip"
OUT.mkdir(parents=True, exist_ok=True)
G = pd.read_csv(TEAM / "tip_ranked.csv")
URL = "https://mast.stsci.edu/api/v0/invoke"


def cone(row):
    k = int(row["index"])
    ra, dec = float(row.ra), float(row.dec)
    req = {"service": "Mast.Caom.Cone", "format": "json", "pagesize": 1000,
           "params": {"ra": ra, "dec": dec, "radius": 0.03}}
    try:
        r = requests.post(URL, data={"request": json.dumps(req)}, timeout=(15, 180))
        j = r.json()
        d = pd.DataFrame(j.get("data", []))
        if len(d) == 0:
            return k, None
        d = d[(d.obs_collection == "TESS") & (d.dataproduct_type == "timeseries")]
        if len(d) == 0:
            return k, None
        d["dist"] = np.hypot((d.s_ra - ra) * np.cos(np.radians(dec)), d.s_dec - dec) * 3600
        tg = d.groupby("target_name").agg(dist=("dist", "min"),
                                          nsec=("sequence_number", "nunique"),
                                          prov=("provenance_name", lambda x: ",".join(sorted(set(x)))),
                                          sra=("s_ra", "mean"), sdec=("s_dec", "mean")).sort_values("dist")
        if len(tg) == 0 or tg.iloc[0].dist > 60:
            return k, None
        tic = str(tg.index[0])
        z = d[d.target_name == tic].drop_duplicates("sequence_number").sort_values("sequence_number")
        return k, dict(tic=tic, dist=float(tg.iloc[0].dist),
                       nsec=int(tg.iloc[0].nsec), prov=str(tg.iloc[0].prov),
                       sectors=[int(x) for x in z.sequence_number],
                       exptimes=[float(x) for x in z.t_exptime],
                       tmin=[float(x) for x in z.t_min], tmax=[float(x) for x in z.t_max])
    except Exception as e:
        return k, dict(error=repr(e)[:200])


if __name__ == "__main__":
    top = G.head(160).reset_index()
    res = {}
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(cone, row) for _, row in top.iterrows()]
        for i, fut in enumerate(cf.as_completed(futs), 1):
            k, val = fut.result()
            if val is not None:
                res[str(k)] = val
            if i % 10 == 0 or i <= 5:
                print(i, "done", round(time.time() - t0, 1), "saved", len(res),
                      "good>=3", sum(1 for v in res.values() if isinstance(v, dict) and v.get("nsec", 0) >= 3),
                      flush=True)
            (OUT / "cone_selection.json").write_text(json.dumps(res, indent=1))
    good = {k: v for k, v in res.items() if isinstance(v, dict) and v.get("nsec", 0) >= 3}
    print("TOTAL", len(res), "GOOD", len(good))
    (OUT / "cone_good.json").write_text(json.dumps(good, indent=1))
