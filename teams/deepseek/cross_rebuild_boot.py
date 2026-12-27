"""Rebuild bootstrap arrays from saved per-eclipse table (fix key-name bug)."""
import pathlib
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
MD = TEAM / "cross_377278259_measurements"
ec = pd.read_csv(MD / "eclipses.csv")
valid = ec[ec["ok"] == True].copy()
rng = np.random.default_rng(20261225)
arrays = {}
B = 2000
for (tic, sector, channel), g in valid.groupby(["tic", "sector", "channel"]):
    n = len(g)
    if n < 2:
        continue
    D = g.D.to_numpy(float)
    dur = g.dur_h.to_numpy(float)
    bd = np.empty(B); bh = np.empty(B)
    for b in range(B):
        ix = rng.integers(0, n, n)
        bd[b] = D[ix].mean(); bh[b] = dur[ix].mean()
    key = f"{int(tic)}_{int(sector)}_{channel}"
    arrays[key + "_depth"] = bd
    arrays[key + "_dur"] = bh
np.savez_compressed(MD / "bootstrap_arrays.npz", **arrays)
print("wrote", len(arrays), "keys")
