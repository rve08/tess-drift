"""Prototype alignment run for one target."""
from __future__ import annotations
import sys
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_timing as T


def prep(tic, P, Ks=(6, 6)):
    a = L.add_relflux(L.read_asassn(tic))
    a = a[a.band.isin(["g", "V"])].copy()
    a["kb"] = np.floor((a.t + 365) / 150).astype(int)
    cnt = a.groupby("kb").size()
    keep = cnt[cnt >= 25].index
    a = a[a.kb.isin(keep)].copy()
    blocks = sorted(a.kb.unique())
    m = {b: i for i, b in enumerate(blocks)}
    a["block"] = a.kb.map(m)
    bands = ["g", "V"]
    a["bi"] = a.band.map({b: i for i, b in enumerate(bands)})
    return a, blocks, bands


def main():
    tic = int(sys.argv[1]) if len(sys.argv) > 1 else 354158980
    P = float(pd.read_csv(L.CACHE / "targets_input.csv").set_index("tic").loc[tic, "P_in"])
    a, blocks, bands = prep(tic, P)
    # only bands with >=100 points
    used = [b for b in bands if (a.bi[a.band == b]).size >= 100]
    print(tic, "P", P, "N", len(a), "bands", a.band.value_counts().to_dict(), "blocks", len(blocks))
    Ks = tuple(6 if b == "g" else 6 for b in used)
    a["bi"] = a.band.map({b: i for i, b in enumerate(used)})
    res = T.run_alignment(a.t.values, a.y.values, a.sig.values, a.bi.values,
                          a.block.values, len(blocks), Ks, P, iters=8, verbose=True)
    tt = np.array([(a.t[a.block == i].min() + a.t[a.block == i].max()) / 2 for i in range(len(blocks))])
    out = pd.DataFrame(dict(block=np.arange(len(blocks)), tmid=tt, D=res["D"], err=res["err"],
                            n=res["n"], chi2=res["chi2"], chi2red=res["chi2"] / np.maximum(1, res["n"] - 3)))
    print(out.to_string(index=False, float_format=lambda x: f"{x:9.1f}"))
    print("phi_min", res["phi_min"])


if __name__ == "__main__":
    main()
