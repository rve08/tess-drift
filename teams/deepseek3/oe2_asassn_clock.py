"""57-ds3-b: ASAS-SN 50-day block eclipse-delay clock for the 11 scan-angle stars."""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import new_hidden_clock_timing as T  # noqa: E402
import knh_clock_run as K  # noqa: E402

C = TEAM / "cache" / "odd_eclipses"
OUT = C / "scanangle"
AS = OUT / "asassn"
OUTFILE = OUT / "oc_asassn.csv"
samp = pd.read_csv(C / "scanangle_sample.csv", dtype={"source_id": str, "tic": str})
COLS = ["source_id", "tic", "block_id", "t_centre", "delay_s", "delay_err_s", "n_points",
        "span_days", "n_cycles", "chi2red", "bands", "Ks"]


def prep(key, P):
    p = AS / f"asassn_{key}.csv"
    lines = open(p, encoding="utf8", errors="replace").read().splitlines()
    hi = next(i for i, l in enumerate(lines) if not l.startswith("#"))
    d = pd.read_csv(p, skiprows=hi, comment="#")
    d = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & np.isfinite(d.mag_err)
          & (d.mag_err > 0) & (d.bjd > 2457000 - 365)].copy()
    d["t"] = d.bjd.astype(float) - 2457000.0
    d["band"] = d.band.astype(str)
    used = [b for b in ["g", "V"] if (d.band == b).sum() >= 100]
    d = d[d.band.isin(used)].copy()
    if len(used) == 0:
        return None
    for b, g in d.groupby("band"):
        med = np.median(g.mag)
        fac = 10 ** (-0.4 * (g.mag - med))
        d.loc[g.index, "y"] = fac.values - 1.0
        d.loc[g.index, "sig"] = (0.921034 * g.mag_err * fac).values
    d = d[np.isfinite(d.y) & np.isfinite(d.sig) & (d.sig > 0)].copy()
    kb = np.floor((d.t + 365) / 50).astype(int)
    d["kb"] = kb
    # keep blocks that the frozen rule allows: >=25 points and >=10 points in the strongest band
    keep = []
    for k, g in d.groupby("kb"):
        if len(g) >= 25 and g.band.value_counts().max() >= 10:
            keep.append(k)
    d = d[d.kb.isin(keep)].copy()
    if not len(d):
        return None
    blocks = sorted(d.kb.unique())
    d["block"] = d.kb.map({b: i for i, b in enumerate(blocks)}).astype(int)
    d["bi"] = d.band.map({b: i for i, b in enumerate(used)}).astype(int)
    return d, blocks, used


def main(only=None):
    rows = []
    if OUTFILE.exists():
        rows = pd.read_csv(OUTFILE, dtype={"tic": str, "source_id": str}).to_dict("records")
    done = set(str(r["tic"]) for r in rows)
    for _, sr in samp.iterrows():
        tic = str(sr.tic) if pd.notna(sr.tic) else str(sr.source_id)
        key = tic
        if only and key not in only:
            continue
        if key in done:
            continue
        P = float(sr.P_pair)
        print("\n=== ASAS-SN", key, sr.source_id, "P_pair", P, flush=True)
        st = time.time()
        pr = prep(key, P)
        if pr is None:
            print(" no usable ASAS-SN bands/blocks", flush=True)
            # record sentinel? leave absent, report text later
            continue
        a, blocks, used = pr
        print(" N", len(a), "blocks", len(blocks), "bands", used,
              a.band.value_counts().to_dict(), flush=True)
        try:
            r = K.align_one(a.t.values, a.y.values, a.sig.values, a.bi.values, len(used),
                            a.block.values, len(blocks), P,
                            Ks0=tuple(6 for _ in used), verbose=True, labels=a.kb.values, minpts=25)
        except Exception as exc:  # noqa: BLE001
            print(" align failed", repr(exc)[:200], flush=True)
            continue
        print("  Ks", r["Ks"], "clipped", r["clipped"], "N after", len(r["t"]), flush=True)
        for m in range(r["nblock"]):
            sel = r["block"] == m
            if not sel.any():
                continue
            if not (r["err"][m] < P * 86400.0 / 8.0):
                print("  drop block (err large)", m, r["err"][m], flush=True)
                continue
            tt = r["t"][sel]
            kb = int(np.median(r["labels"][sel]))
            row = dict(source_id=str(sr.source_id), tic=tic, block_id=kb,
                       t_centre=float(np.mean(tt)), delay_s=float(r["D"][m]),
                       delay_err_s=float(r["err"][m]), n_points=int(r["n"][m]),
                       span_days=float(tt.max() - tt.min()),
                       n_cycles=float((tt.max() - tt.min()) / P),
                       chi2red=float(r["chi2"][m] / max(1, r["n"][m] - 3)),
                       bands="+".join(used), Ks=str(r["Ks"]))
            rows.append(row)
        pd.DataFrame(rows, columns=COLS).to_csv(OUTFILE, index=False)
        print("  saved", len(rows), "rows total; this star", round(time.time() - st, 1), "s", flush=True)
    pd.DataFrame(rows, columns=COLS).to_csv(OUTFILE, index=False)
    print("done", len(rows), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
