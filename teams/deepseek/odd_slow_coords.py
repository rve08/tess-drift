"""68-ds-a: Gaia DR4 coordinates for the SB1/NSS rows that have ra=dec=NULL in the NSS table."""
from __future__ import annotations

import io
import pathlib
import sys
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
URL = "https://gea.esac.esa.int/tap-server/tap/sync"


def main():
    d = pd.read_csv(OUT / "eligible_pre_tics.csv", low_memory=False)
    sys.path.insert(0, str(TEAM / "pylibs_wronglaps"))
    nss = pd.read_parquet(TEAM / "cache" / "wrong_laps" / "nss_in_eb.parquet",
                          columns=["source_id", "period", "ra", "dec"])
    sl = nss.sort_values(["source_id", "period"]).groupby("source_id").tail(1)
    d = d.merge(sl[["source_id", "ra", "dec"]], on="source_id", how="left")
    miss = d[d.ra.isna() | d.dec.isna()].source_id.astype("int64").tolist()
    print("missing coords", len(miss), flush=True)
    cache = OUT / "gaia_missing_coords.csv"
    done = pd.read_csv(cache) if cache.exists() else pd.DataFrame(
        columns=["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax"])
    todo = [s for s in miss if s not in set(done.source_id.astype("int64"))]
    for i in range(0, len(todo), 20):
        chunk = todo[i:i + 20]
        ids = ",".join(str(int(x)) for x in chunk)
        q = ("SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax FROM gaiadr4.gaia_source "
             f"WHERE source_id IN ({ids})")
        for k in range(4):
            try:
                t0 = time.time()
                r = requests.get(URL, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                              "FORMAT": "csv", "QUERY": q}, timeout=300)
                r.raise_for_status()
                new = pd.read_csv(io.StringIO(r.text))
                done = pd.concat([done, new], ignore_index=True)
                done.to_csv(cache, index=False)
                print(i, len(new), round(time.time() - t0, 1), "s", flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print("err", i, k, repr(exc)[:150], flush=True)
                time.sleep(5 + 5 * k)
    print("fetched", len(done), "of", len(miss), flush=True)
    # populate coords for all eligible, from NSS where present else Gaia query
    m = d.merge(done, on="source_id", how="left", suffixes=("", "_gaia"))
    m["ra"] = m["ra"].fillna(m["ra_gaia"])
    m["dec"] = m["dec"].fillna(m["dec_gaia"])
    m.to_csv(OUT / "eligible_pre_tics_coords.csv", index=False)
    print("still missing", int((m.ra.isna() | m.dec.isna()).sum()), flush=True)


if __name__ == "__main__":
    main()
