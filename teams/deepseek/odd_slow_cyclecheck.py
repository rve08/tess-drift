import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
import odd_slow_lib as L
s = pd.read_csv(r"teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
d = pd.read_csv(r"teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("rank_all")
for rank in [7, 12, 42]:
    r = s.loc[rank]; o = d.loc[rank]
    lc = L.load_star(int(r.tic), r.ra, r.dec)
    t, y, sec = lc["t"], lc["y"], lc["sec"]
    P = o.P_slow
    print("rank", rank, "tic", int(r.tic), "P", P, "phase", o.s_phase, "W", o.W_full_bins)
    print("t range", t.min(), t.max(), "n", len(t), "sectors", [(int(k), int(v)) for k, v in zip(*np.unique(sec, return_counts=True))])
    for sct in np.unique(sec):
        m = sec == sct
        print("  sec", int(sct), round(t[m].min(), 1), round(t[m].max(), 1), len(t[m]),
              "phases", round((t[m].min() / P) % 1, 3), round((t[m].max() / P) % 1, 3))
    for c in [int(x) for x in str(o.pc_full_depths).split(";")[:0]] or []:
        pass
    # details for the flagged cycles
    print("pc:", o.pc_full_depths[:500])
