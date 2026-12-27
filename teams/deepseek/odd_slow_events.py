import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
import odd_slow_lib as L

s = pd.read_csv(r"teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
a = pd.read_csv(r"teams/deepseek/cache/odd_slow/odd_slow_analysis.csv").set_index("rank_all")
for rank in [217, 232, 221, 128, 42]:
    r = s.loc[rank]; o = a.loc[rank]
    lc = L.load_star(int(r.tic), r.ra, r.dec)
    t, y, sec = lc["t"], lc["y"], lc["sec"]
    P = o.P_slow
    # per-cycle depth from analysis saved metrics only
    print("=== rank", rank, "tic", int(r.tic), "P", P, "sigma", o.sigma,
          "s_depth", o.s_depth, "phase", round(o.s_phase or 0, 3) if "s_phase" in o else "",
          "slow_multi", o.slow_multi, "slow_gaia_date", o.slow_gaia_date,
          "phase_match", o.phase_match, "anch_match", o.anch_match,
          "s_to_conj_d", o.s_to_conj_d, "date_err", o.date_err_d)
    # clusters below -3 sigma? use threshold -0.5*box depth
    thr = -0.5 * o.s_depth
    m = y < thr
    idx = np.where(m)[0]
    # group by gaps > 1 day (only among selected times)
    if len(idx) == 0:
        print("  no points below", thr); continue
    groups = []
    cur = [idx[0]]
    for j in idx[1:]:
        if t[j] - t[cur[-1]] > 1.0:
            groups.append(cur); cur = [j]
        else:
            cur.append(j)
    groups.append(cur)
    print("  n dips below half depth:", len(groups))
    for g in groups[:15]:
        tt = t[g]; yy = y[g]
        print("   ", round(float(tt.min()), 2), "-", round(float(tt.max()), 2),
              "dur", round(float(tt.max() - tt.min()), 2), "d", "n", len(g),
              "min", round(float(yy.min()), 4), "mean", round(float(yy.mean()), 4),
              "phase", round(float((tt.mean() / P) % 1), 3),
              "cycle", int(np.floor(tt.mean() / P)),
              "sec", sorted(set(sec[g].astype(int)))[:4])
