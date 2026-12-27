import sys
sys.path.insert(0, r"teams/deepseek")
sys.path.insert(0, r"teams/deepseek/pylibs_wronglaps")
import numpy as np, pandas as pd
import odd_slow_lib as L
s = pd.read_csv(r"teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
d = pd.read_csv(r"teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("rank_all")
for rank in [65, 141, 57]:
    r = s.loc[rank]; o = d.loc[rank]
    lc = L.load_star(int(r.tic), r.ra, r.dec)
    t, y, sec = lc["t"], lc["y"], lc["sec"]
    P = o.P_slow
    sd = L.dip_full(t, y, sec, P)
    print("=== rank", rank, "tic", int(r.tic), "P", P, "e", r.eccentricity, "om", r.arg_periastron,
          "i", r.inclination_nss, "m", o.m1, o.m2, "fluxratio", o.fluxratio)
    print(" phases c1,c2:", o.conj1_phase, o.conj2_phase, "primary", sd["phase"],
          "best depth", sd["depth"], "width", sd["width"],
          "date_err", o.date_err_d, "s_to_conj_d", o.s_to_conj_d,
          "other_z", o.other_z, "secwin z/depth", o.sec_in_window_z, o.sec_in_window_depth,
          "S2c", o.S2c, "S3c", o.S3c)
    # folded profile around primary and other conjunction, 20 bins around each
    ph = (t / P) % 1.0
    for name, c in [("primary", sd["phase"]), ("other", o.conj_other if "conj_other" in o else o.conj2_phase)]:
        m = np.abs((ph - c + 0.5) % 1 - 0.5) < 0.04
        print(" ", name, "phase", round(float(c), 4), "n in +-0.04", int(m.sum()))
        edges = np.linspace(c - 0.04, c + 0.04, 21)
        for j in range(20):
            mm = (np.abs(((ph - (edges[j] + edges[j + 1]) / 2 + 0.5) % 1) - 0.5) < 0.002)
            if mm.sum() > 5:
                print("    ", round(float(edges[j] - c), 3), round(float((y[mm].mean()) * 100), 3), int(mm.sum()))
    # all events below 3 sigma
    sg = L.robust_sigma(y)
    m = y < -3 * sg
    idx = np.where(m)[0]
    if len(idx):
        groups = []; cur = [idx[0]]
        for j in idx[1:]:
            if t[j] - t[cur[-1]] > 1.0:
                groups.append(cur); cur = [j]
            else: cur.append(j)
        groups.append(cur)
        print(" n clusters < -3sigma:", len(groups), "first 20:")
        for g in groups[:20]:
            tt = t[g]; yy = y[g]
            print("   ", round(float(tt.mean()), 2), "phase", round(float((tt.mean() / P) % 1), 4),
                  "min%", round(float(yy.min() * 100), 2), "n", len(g),
                  "dur", round(float(tt.max() - tt.min()), 2))
