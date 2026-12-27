"""68-ds-a: TIC crossmatch in rank order, apply TIC exclusions, save the 300-star sample."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.mast import Catalogs

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_select import collect_exclusions  # noqa: E402


def one(args):
    sid, ra, dec, gmed = args
    for k in range(5):
        try:
            t = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"), radius=0.006 * u.deg,
                                      catalog="TIC")
            df = t.to_pandas()
            df = df[df["Tmag"].notna()]
            df = df[(df["Tmag"] - gmed).abs() < 1.7]
            if df.empty:
                return dict(source_id=sid, tic=np.nan, Tmag=np.nan, dstArcSec=np.nan,
                            tic_ra=np.nan, tic_dec=np.nan, n_cand=0)
            x = df.loc[df["dstArcSec"].idxmin()]
            r = dict(source_id=sid, tic=int(x["ID"]), Tmag=float(x["Tmag"]),
                     dstArcSec=float(x["dstArcSec"]), tic_ra=float(x["ra"]),
                     tic_dec=float(x["dec"]), n_cand=int(len(df)))
            for c in ("rad", "mass", "Teff", "logg", "lumclass"):
                r[c] = x.get(c, np.nan)
            return r
        except Exception as exc:  # noqa: BLE001
            print("err", sid, repr(exc)[:120], flush=True)
            time.sleep(3 + 3 * k)
    return dict(source_id=sid, tic=np.nan, Tmag=np.nan, dstArcSec=np.nan, tic_ra=np.nan,
                tic_dec=np.nan, n_cand=-1)


def main():
    src = OUT / "eligible_pre_tics_coords.csv"
    if not src.exists():
        src = OUT / "eligible_pre_tics.csv"
    d = pd.read_csv(src, low_memory=False)
    if "ra" not in d.columns:
        sys.path.insert(0, str(TEAM / "pylibs_wronglaps"))
        nss = pd.read_parquet(TEAM / "cache" / "wrong_laps" / "nss_in_eb.parquet",
                              columns=["source_id", "period", "ra", "dec"])
        sl = nss.sort_values(["source_id", "period"]).groupby("source_id").tail(1)
        d = d.merge(sl[["source_id", "ra", "dec"]], on="source_id", how="left")
    d = d[d.ra.notna() & d.dec.notna()].copy()
    d["cosi"] = np.cos(np.deg2rad(d.inclination)).abs().fillna(1.0)
    d["rv"] = d.rv_n_obs_primary.fillna(0)
    d = d.sort_values(["g_skewness", "cosi", "rv", "period", "source_id"],
                      ascending=[False, True, False, True, True]).reset_index(drop=True)
    d["rank_all"] = np.arange(1, len(d) + 1)
    ex_ids, ex_tics, _ = collect_exclusions()
    cache = OUT / "tic_match.csv"
    done = pd.read_csv(cache) if cache.exists() else pd.DataFrame(
        columns=["source_id", "tic", "Tmag", "dstArcSec", "tic_ra", "tic_dec", "n_cand",
                 "rad", "mass", "Teff", "logg", "lumclass"])
    print("eligible", len(d), "cached tics", len(done), flush=True)
    pos = 0
    selected = pd.DataFrame()
    while len(selected) < 300 and pos < len(d):
        batch = d.iloc[pos:pos + 60]
        pos += 60
        todo = batch[~batch.source_id.isin(done.source_id)]
        if len(todo):
            tasks = list(zip(todo.source_id, todo.ra, todo.dec, todo.g_median))
            rows = []
            t0 = time.time()
            with cf.ThreadPoolExecutor(2) as ex:
                for r in ex.map(one, tasks):
                    rows.append(r)
            new = pd.DataFrame(rows)
            done = pd.concat([done, new], ignore_index=True)
            done.to_csv(cache, index=False)
            print("batch", pos, "queried", len(tasks), "cached", len(done),
                  round(time.time() - t0, 1), "s", flush=True)
        m = d.merge(done, on="source_id", how="left")
        m = m[~m.tic.isin(ex_tics) & m.tic.notna()].copy()
        selected = m.head(300).copy()
        out = m.head(300)[["rank_all"] + [c for c in m.columns if c != "rank_all"]]
        out.to_csv(OUT / "odd_slow_sample300.csv", index=False)
    print("selected", len(selected), "of 300; scanned", pos, "of", len(d), flush=True)
    print(selected[["source_id", "tic", "g_median", "Tmag", "period", "g_skewness",
                    "inclination", "rv_n_obs_primary", "solution_type"]].head(20).to_string())


if __name__ == "__main__":
    main()
