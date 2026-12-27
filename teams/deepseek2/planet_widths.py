"""Measure eclipse durations at several depth fractions from the aligned templates."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import planet_timing as pt

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"


def widths(grid, val, frac):
    d = -val
    mx = d.max()
    lev = frac * mx
    k = int(np.argmax(d))
    left = None
    for i in range(k, 0, -1):
        if d[i - 1] < lev <= d[i]:
            f = (lev - d[i - 1]) / (d[i] - d[i - 1])
            left = grid[i - 1] + f * (grid[i] - grid[i - 1])
            break
    right = None
    for i in range(k, len(grid) - 1):
        if d[i + 1] < lev <= d[i]:
            f = (lev - d[i + 1]) / (d[i] - d[i + 1])
            right = grid[i] + f * (grid[i + 1] - grid[i])
            break
    if left is None or right is None:
        return np.nan, np.nan
    return right - left, 0.5 * (right + left)


def main():
    valid = pd.read_csv(OUT / "planet_shift_valid.csv")
    valid = valid[valid.valid]
    rows = []
    for tic in pt.STARS:
        st = pt.STARS[tic]
        P = st["P"]
        ds = dict(pt.datasets(tic))["clean"]
        sects = [dict(z, P=P) for z in ds]
        for z in sects:
            z["y"] = z["y"] / np.nanmedian(z["y"])
        for kind, valfile in [("clean", valid), ("qlp_rep", valid)]:
            try:
                ds = dict(pt.datasets(tic))[kind]
            except KeyError:
                continue
            sects = [dict(z, P=P) for z in ds]
            for z in sects:
                z["y"] = z["y"] / np.nanmedian(z["y"])
            for typ in ("p", "s"):
                vv = valid[(valid.tic == tic) & (valid.kind == kind) & (valid.type == typ)]
                if not len(vv):
                    continue
                shifts = dict(zip(vv.sector.astype(int), vv.delta))
                tpl = pt.build_template(sects, st["c"][typ], st["W"][typ], shifts)
                if tpl is None:
                    continue
                grid, val = tpl
                for frac in (0.5, 0.2, 0.1, 0.05, 0.01):
                    w, cen = widths(grid, val, frac)
                    rows.append(dict(tic=tic, kind=kind, type=typ, frac=frac,
                                     width_phase=w, width_days=w * P, center=cen,
                                     depth=-val.min()))
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "planet_template_widths.csv", index=False)
    pd.set_option("display.width", 320)
    print(d.pivot_table(index=["tic", "kind", "frac"], columns="type",
                        values="width_days").round(4).to_string())
    print("\nwidth ratio p/s:")
    p = d.pivot_table(index=["tic", "kind", "frac"], columns="type", values="width_days")
    p["p_over_s"] = p["p"] / p["s"]
    print(p.round(3).to_string())


if __name__ == "__main__":
    main()
