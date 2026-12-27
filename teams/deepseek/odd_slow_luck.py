"""68-ds-a: luck tests. (1) fold at 100 random periods 15-700 d for every slow eclipser;
(2) chance share of random conjunction phases falling inside the actual +-2 sigma date window."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_lib import dip_full, load_star  # noqa: E402


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def main():
    a = pd.read_csv(OUT / "odd_slow_analysis.csv", low_memory=False)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False).drop_duplicates("source_id")
    coords = sga.set_index("source_id")[["ra", "dec"]]
    slow = a[a.status == "slow"].sort_values("rank_all")
    rng = np.random.default_rng(20261226)
    rng2 = np.random.default_rng(20261227)
    rows = []
    for i, (_, r) in enumerate(slow.iterrows()):
        ra = float(coords.loc[r.source_id, "ra"]); dec = float(coords.loc[r.source_id, "dec"])
        lc = load_star(int(r.tic), ra, dec)
        if lc is None:
            continue
        t, y, sec = lc["t"], lc["y"], lc["sec"]
        thr = r.depth_thr
        npass = 0
        for _ in range(100):
            P = float(10 ** rng.uniform(np.log10(15), np.log10(700)))
            sd = dip_full(t, y, sec, P)
            if sd["z"] >= 20 and sd["depth"] >= thr and sd["ncyc"] >= 2:
                npass += 1
        # random-date test
        P = r.P_slow
        sig = max(r.date_err_d, 0.01 * P) if np.isfinite(r.date_err_d) else 0.01 * P
        win = min(1.0, 4.0 * sig / P)
        cps = [c for c in (r.conj1_phase, r.conj2_phase) if np.isfinite(c)]
        match = False
        if cps and np.isfinite(r.s_to_conj_d):
            match = bool(r.s_to_conj_d <= 2 * sig)
        nd = 0
        if cps:
            phs = rng2.random(2000)
            for c in cps:
                nd += int((np.abs(wrap(phs - c)) <= 2 * sig / P).sum())
            chance = nd / (2000.0 * len(cps))
        else:
            chance = np.nan
        rows.append(dict(rank_all=int(r.rank_all), tic=int(r.tic), P_slow=P, s_z=r.s_z,
                         s_depth=r.s_depth, s_ncyc=int(r.s_ncyc), depth_thr=thr,
                         rand_npass=int(npass), rand_frac=npass / 100.0,
                         date_err_d=r.date_err_d, sig_t_used=sig,
                         s_to_conj_d=r.s_to_conj_d, date_match=match,
                         date_random_chance=chance))
        if (i + 1) % 20 == 0:
            print("luck", i + 1, "/", len(slow), flush=True)
            pd.DataFrame(rows).to_csv(OUT / "odd_slow_luck.csv", index=False)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "odd_slow_luck.csv", index=False)
    print("stars", len(out), "random-period mean frac", out.rand_frac.mean(),
          "median", out.rand_frac.median(), "any pass stars",
          int((out.rand_npass > 0).sum()), flush=True)
    print("date matches observed", int(out.date_match.sum()), "expected random",
          float(out.date_random_chance.fillna(0).sum()), "mean chance",
          out.date_random_chance.mean(), flush=True)


if __name__ == "__main__":
    main()
