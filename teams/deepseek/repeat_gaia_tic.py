"""76-ds-a: merge Gaia coords and match the 130 sampled Gaia sources to TIC v8."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "repeat_gaia"
SAMPLE = TEAM / "repeat_gaia_sample.csv"


def merge_coords():
    s = pd.read_csv(SAMPLE)
    g = pd.read_csv(OUT / "gaia_coords.csv").drop_duplicates("source_id")
    # the 13 that had coordinates already in join_rows_g145 (is_slowest rows)
    jr = pd.read_parquet(TEAM / "cache" / "wrong_laps" / "join_rows_g145.parquet",
                         columns=["source_id", "ra", "dec", "is_slowest"])
    jr = jr[jr.is_slowest].drop_duplicates("source_id")[["source_id", "ra", "dec"]]
    g = pd.concat([g[["source_id", "ra", "dec"]], jr], ignore_index=True).drop_duplicates("source_id")
    s = s.drop(columns=[c for c in ["ra", "dec"] if c in s.columns])
    s = s.merge(g, on="source_id", how="left")
    s.to_csv(SAMPLE, index=False)
    print("coords now:", int(s.ra.notna().sum()), "of", len(s), flush=True)
    return s


def one(args):
    sid, ra, dec, gmed = args
    from astroquery.mast import Catalogs
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    for k in range(3):
        try:
            t = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=0.006 * u.deg,
                                      catalog="TIC")
            df = t.to_pandas()
            df = df[df["Tmag"].notna()]
            df = df[(df["Tmag"] - gmed).abs() < 1.7]
            if df.empty:
                return {"source_id": int(sid), "tic": "", "Tmag": np.nan, "dstArcSec": np.nan,
                        "tic_ra": np.nan, "tic_dec": np.nan, "n_cand": 0}
            x = df.loc[df["dstArcSec"].idxmin()]
            return {"source_id": int(sid), "tic": str(int(x["ID"])), "Tmag": float(x["Tmag"]),
                    "dstArcSec": float(x["dstArcSec"]), "tic_ra": float(x["ra"]),
                    "tic_dec": float(x["dec"]), "n_cand": int(len(df)),
                    "rad": float(x.get("rad", np.nan)), "mass": float(x.get("mass", np.nan)),
                    "Teff": float(x.get("Teff", np.nan))}
        except Exception as exc:  # noqa: BLE001
            print("err", sid, repr(exc)[:100], flush=True)
            time.sleep(2 + 2 * k)
    return {"source_id": int(sid), "tic": "", "Tmag": np.nan, "dstArcSec": np.nan,
            "tic_ra": np.nan, "tic_dec": np.nan, "n_cand": -1}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = merge_coords()
    cache = OUT / "tic_match.csv"
    done = pd.read_csv(cache) if cache.exists() else pd.DataFrame()
    have = set(done.source_id.astype("int64")) if len(done) else set()
    todo = s[~s.source_id.astype("int64").isin(have)].copy()
    print("todo", len(todo), flush=True)
    rows = done.to_dict("records") if len(done) else []
    tasks = list(zip(todo.source_id, todo.ra, todo.dec, todo.g_median))
    t0 = time.time()
    with cf.ThreadPoolExecutor(3) as ex:
        for i, r in enumerate(ex.map(one, tasks)):
            rows.append(r)
            if (i + 1) % 10 == 0 or i == len(tasks) - 1:
                pd.DataFrame(rows).to_csv(cache, index=False)
                print(i + 1, "/", len(tasks), round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(cache, index=False)
    m = s.merge(out, on="source_id", how="left")
    m.to_csv(OUT / "sample_with_tics.csv", index=False)
    print("matched", int(m.tic.notna().sum()), "of", len(m),
          "median dst", round(float(m.dstArcSec.median()), 2), flush=True)


if __name__ == "__main__":
    main()
