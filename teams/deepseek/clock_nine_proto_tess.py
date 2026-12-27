"""Prototype TESS per-sector timing for one target."""
from __future__ import annotations
import sys
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_timing as T


def prep_tess(tic, P):
    tgt = pd.read_csv(L.CACHE / "targets_input.csv").set_index("tic")
    ra, dec = tgt.loc[tic, "ra"], tgt.loc[tic, "dec"]
    lc = pd.read_csv(L.CACHE / "tess_lc_files.csv", dtype={"tic": int, "sector": int})
    lc = lc[lc.tic == tic]
    prov = "TESS-SPOC" if (lc.provenance == "TESS-SPOC").any() else "QLP"
    lc = lc[lc.provenance == prov].sort_values("sector")
    ts, ys, ss, secs, provs = [], [], [], [], []
    for _, r in lc.iterrows():
        tt, y, sig, fc = L.read_tess_row(r, ra, dec)
        good = np.isfinite(sig) & (sig > 0)
        if good.sum() < 0.5 * len(tt):
            # fill missing errors with median positive
            med = np.nanmedian(sig) if np.isfinite(sig).any() else 1e-4
            sig = np.where(good, sig, med)
            good = np.ones(len(tt), bool)
        ts.append(tt[good]); ys.append(y[good]); ss.append(sig[good])
        secs.append(np.full(good.sum(), int(r.sector))); provs.append(np.full(good.sum(), prov))
    t = np.concatenate(ts); y = np.concatenate(ys); sig = np.concatenate(ss)
    sec = np.concatenate(secs)
    return t, y, sig, sec, prov


def main():
    tic = int(sys.argv[1]) if len(sys.argv) > 1 else 354158980
    P = float(pd.read_csv(L.CACHE / "targets_input.csv").set_index("tic").loc[tic, "P_in"])
    t, y, sig, sec, prov = prep_tess(tic, P)
    secs = sorted(set(sec))
    block = np.searchsorted(secs, sec)
    print(tic, prov, "N", len(t), "sectors", secs, "npts", [int((sec == s).sum()) for s in secs])
    res = T.run_alignment(t, y, sig, np.zeros(len(t), int), block, len(secs), (8,), P, iters=8, verbose=True)
    print("D", np.round(res["D"], 1))
    print("err", np.round(res["err"], 1))
    print("n", res["n"], "chi2red", np.round(res["chi2"] / np.maximum(1, res["n"] - 2), 2))
    print("phi_min", res["phi_min"])


if __name__ == "__main__":
    main()
