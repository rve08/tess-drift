"""65-ds-a stage 1: fold every sampled star at P_eb and P_slow, save dip statistics."""
from __future__ import annotations

import pathlib
import pickle
import sys
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
from wrong_laps_curve import load_star, dip_stat  # noqa: E402

OUT = TEAM / "cache" / "wrong_laps"


def main():
    s = pd.read_csv(OUT / "samples_with_tics.csv")
    s = s[s.tic.notna()].copy()
    cache = OUT / "stage1_partial.pkl"
    done = pickle.load(open(cache, "rb")) if cache.exists() else {}
    t0 = time.time()
    for i, r in s.iterrows():
        sid = int(r.source_id)
        if sid in done:
            continue
        d = load_star(r.tic, r.ra, r.dec)
        if d is None:
            done[sid] = {"source_id": sid, "tic": int(r.tic), "group": r.group, "has_lc": False}
            continue
        t, y = d["t"], d["y"]
        P_eb = float(r.p_eb)
        P_slow = float(r.period)
        zf, df, pf, wf = dip_stat(t, y, P_eb)
        zs, ds, ps, ws = dip_stat(t, y, P_slow)
        done[sid] = {
            "source_id": sid, "tic": int(r.tic), "group": r.group, "has_lc": True,
            "npts": int(len(t)), "nfiles": len(d["files"]), "nsec": int(len(np.unique(d["sec"]))),
            "span": float(t.max() - t.min()), "sigma": float(np.median(np.abs(y)) * 1.4826),
            "P_eb": P_eb, "P_slow": P_slow,
            "zf": zf, "df": df, "pf": pf, "wf": wf,
            "zs": zs, "ds": ds, "ps": ps, "ws": ws,
        }
        if (len(done)) % 25 == 0:
            pickle.dump(done, open(cache, "wb"))
            print(len(done), "/", len(s), round(time.time() - t0, 1), "s", flush=True)
    pickle.dump(done, open(cache, "wb"))
    df = pd.DataFrame(done.values())
    df.to_csv(OUT / "stage1.csv", index=False)
    print("done", len(df), "with lc", int(df.has_lc.sum()), round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
