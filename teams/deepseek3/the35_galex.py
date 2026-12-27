"""54-ds3-a part 5: GALEX NUV/FUV cone query (5 arcsec) for the 35."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
URL = "https://mast.stsci.edu/api/v0/invoke"


def post(req, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"request": json.dumps(req)}, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as exc:
            print("retry", repr(exc)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError("MAST GALEX request failed")


def main():
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    g = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_gaia_source.csv",
                    dtype={"source_id": str})
    f = r[r.flag1_robust == True].merge(
        g[["source_id", "ra", "dec"]], on="source_id", how="left")
    allrows = []
    for _, t in f.iterrows():
        req = {"service": "Mast.Galex.Catalog", "format": "json",
               "params": {"ra": float(t.ra), "dec": float(t.dec),
                          "radius": 5.0 / 3600.0, "maxrecords": 100}}
        j = post(req)
        data = j.get("data", [])
        print(t.source_id, "rows", len(data), flush=True)
        for x in data:
            row = dict(x)
            row["source_id"] = t.source_id
            row["rank_right"] = int(t.rank_right)
            row["sep_arcsec"] = float(x.get("distance_arcmin", 9)) * 60.0
            allrows.append(row)
    d = pd.DataFrame(allrows)
    d.to_csv(TEAM / "the35_galex_all.csv", index=False)
    if len(d):
        near = d.sort_values("sep_arcsec").groupby("source_id").head(1)
        near.to_csv(TEAM / "the35_galex.csv", index=False)
        print(near[["rank_right", "source_id", "sep_arcsec", "nuv_mag", "nuv_magerr",
                    "nuv_artifact", "fuv_mag", "fuv_magerr", "fuv_artifact"]].to_string(index=False))


if __name__ == "__main__":
    main()
