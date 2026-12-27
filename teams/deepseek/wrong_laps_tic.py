"""65-ds-a: TIC positional crossmatch for the three frozen samples (3 threads)."""
from __future__ import annotations

import concurrent.futures as cf
import json
import pathlib
import time

import numpy as np
import pandas as pd
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
import astropy.units as u

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
SAMPLE_FILES = {
    "A": "wrong_laps_sample200.csv",
    "B": "wrong_laps_sample100.csv",
    "S": "wrong_laps_sample_sup50.csv",
}


def build_input():
    rs = pd.read_parquet(OUT / "join_rows_g145.parquet")
    coords = rs[rs.is_slowest][["source_id", "ra", "dec"]].drop_duplicates("source_id")
    parts = []
    for grp, fn in SAMPLE_FILES.items():
        d = pd.read_csv(OUT / fn)
        d["group"] = grp
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d = d.merge(coords, on="source_id", how="left")
    # exact Gaia coordinates and G for every sampled source
    g = pd.read_csv(OUT / "sample_gaia_source.csv").rename(
        columns={"ra": "ra_gaia", "dec": "dec_gaia"})
    d = d.drop(columns=[c for c in ["ra", "dec", "g_median"] if c in d.columns]).merge(
        g, on="source_id", how="left")
    d = d.rename(columns={"ra_gaia": "ra", "dec_gaia": "dec", "phot_g_mean_mag": "g_median"})
    d.to_csv(OUT / "samples_with_coords.csv", index=False)
    return d


def one(args):
    sid, ra, dec, gmed = args
    for k in range(3):
        try:
            t = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=0.006 * u.deg,
                                      catalog="TIC")
            df = t.to_pandas()
            df = df[df["Tmag"].notna()]
            df = df[(df["Tmag"] - gmed).abs() < 1.7]
            if df.empty:
                return {"source_id": sid, "tic": "", "Tmag": np.nan, "dstArcSec": np.nan,
                        "tic_ra": np.nan, "tic_dec": np.nan, "n_cand": 0}
            x = df.loc[df["dstArcSec"].idxmin()]
            return {"source_id": sid, "tic": str(int(x["ID"])), "Tmag": float(x["Tmag"]),
                    "dstArcSec": float(x["dstArcSec"]), "tic_ra": float(x["ra"]),
                    "tic_dec": float(x["dec"]), "n_cand": int(len(df)),
                    "rad": float(x.get("rad", np.nan)), "mass": float(x.get("mass", np.nan)),
                    "Teff": float(x.get("Teff", np.nan))}
        except Exception as exc:  # noqa: BLE001
            print("err", sid, repr(exc)[:100], flush=True)
            time.sleep(2 + 2 * k)
    return {"source_id": sid, "tic": "", "Tmag": np.nan, "dstArcSec": np.nan,
            "tic_ra": np.nan, "tic_dec": np.nan, "n_cand": -1}


def main():
    d = build_input()
    cache = OUT / "tic_match.csv"
    done = pd.read_csv(cache) if cache.exists() else pd.DataFrame()
    todo = d[~d.source_id.isin(done.get("source_id", pd.Series(dtype=int)))].copy()
    print("todo", len(todo), flush=True)
    rows = done.to_dict("records") if len(done) else []
    tasks = list(zip(todo.source_id, todo.ra, todo.dec, todo.g_median))
    t0 = time.time()
    with cf.ThreadPoolExecutor(3) as ex:
        for i, r in enumerate(ex.map(one, tasks)):
            rows.append(r)
            if (i + 1) % 20 == 0 or i == len(tasks) - 1:
                pd.DataFrame(rows).to_csv(cache, index=False)
                print(i + 1, "/", len(tasks), round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(cache, index=False)
    m = d.merge(out, on="source_id", how="left")
    m.to_csv(OUT / "samples_with_tics.csv", index=False)
    print("matched", m.tic.notna().sum(), "of", len(m), "median dst", m.dstArcSec.median(), flush=True)


if __name__ == "__main__":
    main()
