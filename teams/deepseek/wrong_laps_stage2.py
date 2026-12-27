"""65-ds-a stage 2: dip_full (with distinct cycles/sectors) at P_eb and P_slow."""
from __future__ import annotations

import pathlib
import pickle
import sys
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
from wrong_laps_curve import load_star, dip_full  # noqa: E402

OUT = TEAM / "cache" / "wrong_laps"


def main():
    s = pd.read_csv(OUT / "samples_with_tics.csv")
    s = s[s.tic.notna()].copy()
    cache = OUT / "stage2_partial.pkl"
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
        t, y, sec = d["t"], d["y"], d["sec"]
        out = {"source_id": sid, "tic": int(r.tic), "group": r.group, "has_lc": True,
               "npts": int(len(t)), "nsec": int(len(np.unique(sec))),
               "span": float(t.max() - t.min()),
               "P_eb": float(r.p_eb), "P_slow": float(r.period),
               "sigma": float(np.median(np.abs(y)) * 1.4826)}
        for tag, P in (("f", float(r.p_eb)), ("s", float(r.period))):
            dd = dip_full(t, y, sec, P)
            for k, v in dd.items():
                out[f"{tag}_{k}"] = v
        done[sid] = out
        if len(done) % 25 == 0:
            pickle.dump(done, open(cache, "wb"))
            print(len(done), "/", len(s), round(time.time() - t0, 1), "s", flush=True)
    pickle.dump(done, open(cache, "wb"))
    pd.DataFrame(done.values()).to_csv(OUT / "stage2.csv", index=False)
    print("done", len(done), round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
