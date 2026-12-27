"""P/2 branch unwrapping for the eclipse-clock delays.

Near-equal eclipses make the template minimum ambiguous by P/2 (the
secondary).  For each star and instrument, sort by time and choose the
multiple of P/2 that makes each delay continuous with the previous one.
Records the raw delay and the branch shift.  Reads new_hidden_clock_oc.csv
and writes new_hidden_clock_oc_unwrapped.csv.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
TGT = pd.read_csv(TEAM / "cache" / "new_hidden" / "targets.csv", dtype={"ID": str})
P_IN = dict(zip(TGT.ID, TGT.P_in.astype(float)))


def unwrap_group(g, half):
    g = g.sort_values("t_centre").reset_index(drop=True)
    raw = g.delay_s.to_numpy(float)
    out = raw.copy()
    shifts = np.zeros(len(g), int)
    for i in range(1, len(g)):
        ref = np.median(out[max(0, i - 3):i])
        cand = [raw[i] + k * half for k in (-1, 0, 1)]
        j = int(np.argmin(np.abs(np.array(cand) - ref)))
        out[i] = cand[j]
        shifts[i] = (-1, 0, 1)[j]
    g["delay_raw_s"] = raw
    g["delay_s"] = out
    g["halfperiod_shift"] = shifts
    return g


def main():
    d = pd.read_csv(TEAM / "new_hidden_clock_oc.csv", dtype={"tic": str})
    out = []
    for (tic, inst), g in d.groupby(["tic", "instrument"]):
        half = float(P_IN[tic]) * 86400.0 / 2.0
        out.append(unwrap_group(g, half))
    u = pd.concat(out).sort_values(["tic", "instrument", "t_centre"]).reset_index(drop=True)
    u.to_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", index=False)
    moved = u[u.halfperiod_shift != 0]
    print("rows", len(u), "branch shifts", len(moved))
    if len(moved):
        print(moved[["tic", "instrument", "label", "t_centre", "delay_raw_s", "delay_s",
                     "delay_err_s", "halfperiod_shift"]].to_string(index=False))
    return u


if __name__ == "__main__":
    main()
