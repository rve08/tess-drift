import concurrent.futures as cf
import pathlib
import time

import pandas as pd
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord

TEAM = pathlib.Path(__file__).resolve().parent
G = pd.read_csv(TEAM / "tip_ranked.csv")
OUT = TEAM / "cache" / "tip" / "tic_map.json"


def lookup(row):
    i = int(row["index"])
    try:
        ra, dec, gaia = float(row["ra"]), float(row["dec"]), int(row["gaia_dr4"])
        c = Catalogs.query_region(SkyCoord(ra, dec, unit="deg"),
                                  radius=0.01, catalog="TIC")
        d = c.to_pandas()
        m = d[d.GAIA.astype("Int64") == gaia]
        if len(m) == 0:
            return i, None
        r = m.iloc[0]
        return i, dict(tic=str(int(r.ID)), tmag=float(r.Tmag), dist_as=float(
            ((r.ra - ra) * __import__("math").cos(__import__("math").radians(dec))) ** 2 +
            (r.dec - dec) ** 2) ** 0.5 * 3600)
    except Exception as e:
        return i, dict(error=repr(e)[:200])


if __name__ == "__main__":
    rows = list(G.reset_index().itertuples(index=False))
    res = {}
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(lookup, {c: getattr(r, c) for c in r._fields}) for r in rows]
        for k, fut in enumerate(cf.as_completed(futs), 1):
            i, val = fut.result()
            if val is not None:
                res[str(i)] = val
            if k % 50 == 0 or k <= 3:
                print(k, "of", len(futs), round(time.time() - t0, 1), "good", sum(
                    1 for v in res.values() if isinstance(v, dict) and "tic" in v), flush=True)
            if k % 20 == 0:
                OUT.write_text(__import__("json").dumps(res, indent=1))
    OUT.write_text(__import__("json").dumps(res, indent=1))
    print("TOTAL", len(res), "MAPPED", sum(1 for v in res.values() if isinstance(v, dict) and "tic" in v))
