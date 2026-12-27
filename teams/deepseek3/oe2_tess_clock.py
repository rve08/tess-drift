"""57-ds3-b: TESS eclipse-delay (O-C) per sector for the SB1ScanAngleK1 eclipsing sample."""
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

CACHE = TEAM / "cache" / "odd_eclipses" / "scanangle"
TESS_DIR = CACHE / "tess"
OUT = CACHE / "oc_tess.csv"
samp = pd.read_csv(TEAM / "cache" / "odd_eclipses" / "scanangle_sample.csv", dtype={"tic": str, "source_id": str})

COLUMNS = ["source_id", "tic", "sector", "t_centre", "delay_s", "delay_err_s", "n_points",
           "span_days", "n_cycles", "chi2red", "prov", "Ks"]


def prep_one(tic, P):
    files = sorted(TESS_DIR.glob(f"{tic}_*.npz"))
    ts, ys, ss, secs, provs = [], [], [], [], []
    for p in files:
        z = np.load(p)
        t = z["t"].astype(float)
        f = z["f"].astype(float)
        e = z["e"].astype(float)
        med = np.nanmedian(f[np.isfinite(f)])
        y = f / med - 1.0
        sig = e.copy()
        ok = np.isfinite(sig) & (sig > 0)
        if ok.any():
            sig = sig / np.median(sig[ok])
        good = np.isfinite(t) & np.isfinite(y) & np.isfinite(sig) & (sig > 0)
        if good.sum() < 200:
            print("  skip TESS", p.name, "n", int(good.sum()), flush=True)
            continue
        yy = y[good]; tt = t[good]; ss_n = sig[good]
        # scale sigma from the actual scatter about a flexible harmonic fit, as in knh
        Xcols = [np.ones(len(tt))]
        for k in range(1, 11):
            a = 2 * np.pi * k * tt / P
            Xcols += [np.cos(a), np.sin(a)]
        X = np.column_stack(Xcols)
        w = 1.0 / ss_n
        co, *_ = np.linalg.lstsq(X * w[:, None], yy * w, rcond=None)
        r0 = yy - X @ co
        sc = 1.4826 * np.median(np.abs(r0 - np.median(r0)))
        if not np.isfinite(sc) or sc <= 0:
            sc = float(np.std(r0))
        ss.append(ss_n * sc)
        ts.append(tt); ys.append(yy)
        secs.append(np.full(good.sum(), int(p.stem.rsplit("_", 1)[-1])))
        provs.append(str(z["provenance"]))
    if not ts:
        return None
    t = np.concatenate(ts); y = np.concatenate(ys); sig = np.concatenate(ss); sec = np.concatenate(secs)
    blocks = sorted(set(sec))
    a = pd.DataFrame(dict(t=t, y=y, sig=sig, sec=sec))
    a["block"] = a.sec.map({s: i for i, s in enumerate(blocks)}).astype(int)
    a["bi"] = 0
    prov = "+".join(sorted(set(provs)))
    return a, blocks, prov


def main(only=None):
    rows = []
    if OUT.exists():
        rows = pd.read_csv(OUT, dtype={"tic": str, "source_id": str}).to_dict("records")
    done = set(str(r["tic"]) for r in rows)
    for _, sr in samp.iterrows():
        tic = str(sr.tic)
        if pd.isna(sr.tic) or (only and tic not in only) or tic in done:
            continue
        P = float(sr.P_pair)
        print("\n=== TIC", tic, "P_pair", P, sr.source_id, flush=True)
        pr = prep_one(tic, P)
        if pr is None:
            print(" no usable TESS", flush=True)
            continue
        a, blocks, prov = pr
        print(" TESS", prov, "N", len(a), "sectors", blocks, flush=True)
        rt = K.align_one(a.t.values, a.y.values, a.sig.values, a.bi.values, 1, a.block.values,
                         len(blocks), P, Ks0=(8,), verbose=True, labels=a.sec.values, minpts=50)
        print("  Ks", rt["Ks"], "clipped", rt["clipped"], "N after", len(rt["t"]), flush=True)
        for m in range(rt["nblock"]):
            sel = rt["block"] == m
            if not sel.any():
                continue
            if not (rt["err"][m] < P * 86400.0 / 8.0):
                print("  drop TESS sector (err large)", m, rt["err"][m], flush=True)
                continue
            tt = rt["t"][sel]
            sec = int(np.median(rt["labels"][sel]))
            row = dict(source_id=str(sr.source_id), tic=tic, sector=sec,
                       t_centre=float(np.mean(tt)), delay_s=float(rt["D"][m]),
                       delay_err_s=float(rt["err"][m]), n_points=int(rt["n"][m]),
                       span_days=float(tt.max() - tt.min()),
                       n_cycles=float((tt.max() - tt.min()) / P),
                       chi2red=float(rt["chi2"][m] / max(1, rt["n"][m] - 2)),
                       prov=prov, Ks=str(rt["Ks"]))
            rows.append(row)
            print("   ", row, flush=True)
        pd.DataFrame(rows, columns=COLUMNS).to_csv(OUT, index=False)
    print("done rows", len(rows), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
