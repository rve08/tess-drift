"""68-ds-a: is the revised S4 flag a depth change or an eclipse-time shift?"""
from __future__ import annotations
import pathlib, sys
import numpy as np, pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_lib import dip_full, load_star, robust_sigma  # noqa: E402


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def main():
    a = pd.read_csv(OUT / "odd_slow_recheck.csv", low_memory=False)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False).drop_duplicates("source_id")
    coords = sga.set_index("source_id")[["ra", "dec"]]
    slow = a[(a.status == "slow") & (a.S4c.fillna(False) | a.S2c.fillna(False) | a.S3c.fillna(False))]
    rows = []
    for _, r in slow.iterrows():
        lc = load_star(int(r.tic), float(coords.loc[r.source_id, "ra"]),
                       float(coords.loc[r.source_id, "dec"]))
        if lc is None:
            continue
        t, y, sec = lc["t"], lc["y"], lc["sec"]
        P = r.P_slow
        ph = (t / P) % 1.0
        dphi = wrap(ph - r.s_phase)
        cyc = np.floor(t / P - r.s_phase + 0.5).astype("int64")
        evs = []
        for c in np.unique(cyc):
            m = (cyc == c) & (np.abs(dphi) < 0.15)
            if m.sum() < 40:
                continue
            sd = dip_full(t[m], y[m], sec[m], P)
            if sd["z"] < 5:
                continue
            evs.append((int(c), float(sd["depth"]), float(sd["phase"]),
                        float(wrap(sd["phase"] - r.s_phase) * P), int(sd["nwin"]), int(sd["width"]),
                        float(sd["z"])))
        if len(evs) >= 2:
            e = pd.DataFrame(evs, columns=["cycle", "depth", "phase", "shift_d", "nwin", "width", "z"])
            dmean = e.depth.mean()
            drange = (e.depth.max() - e.depth.min()) / dmean if dmean > 0 else np.nan
            shrange = e.shift_d.max() - e.shift_d.min()
            rows.append(dict(rank_all=int(r.rank_all), tic=int(r.tic), P_slow=P,
                             n_events=len(e), depth_mean=dmean, depth_range_rel=drange,
                             shift_range_d=shrange, events=evs,
                             S4c=bool(r.S4c), S2c=bool(r.S2c), S3c=bool(r.S3c)))
        else:
            rows.append(dict(rank_all=int(r.rank_all), tic=int(r.tic), P_slow=P,
                             n_events=len(evs), depth_mean=np.nan, depth_range_rel=np.nan,
                             shift_range_d=np.nan, events=evs,
                             S4c=bool(r.S4c), S2c=bool(r.S2c), S3c=bool(r.S3c)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "odd_slow_s4diag.csv", index=False)
    print("stars", len(out), "S4c", int(out.S4c.sum()))
    print("depth range <1.2 and shift >0.05d:", int(((out.depth_range_rel < 1.2) & (out.shift_range_d > 0.05)).sum()),
          "of S4c", int(out.S4c.sum()))
    print(out.sort_values("depth_range_rel", ascending=False)[
        ["rank_all", "tic", "P_slow", "n_events", "depth_range_rel", "shift_range_d",
         "S4c", "S2c", "S3c"]].head(30).to_string())


if __name__ == "__main__":
    main()
