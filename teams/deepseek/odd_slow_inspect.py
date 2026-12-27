import sys
sys.path.insert(0, r"teams/deepseek")
sys.path.insert(0, r"teams/deepseek/pylibs_wronglaps")
import numpy as np, pandas as pd
import odd_slow_lib as L

s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
a = pd.read_csv("teams/deepseek/cache/odd_slow/odd_slow_analysis.csv").set_index("rank_all")
for rank in [39, 53, 57, 58, 132, 141]:
    r = s.loc[rank]; o = a.loc[rank]
    lc = L.load_star(int(r.tic), r.ra, r.dec)
    t, y, sec = lc["t"], lc["y"], lc["sec"]
    P = o.P_slow
    sd = L.dip_full(t, y, sec, P)
    ph = (t / P) % 1
    idx = np.minimum((ph * 200).astype(int), 199)
    n = np.bincount(idx, minlength=200); m = np.bincount(idx, weights=y, minlength=200)
    mean = np.where(n > 0, m / n, np.nan)
    # smooth 3-bin circular
    sm = np.full(200, np.nan)
    for i in range(200):
        v = [mean[(i + k) % 200] for k in (-1, 0, 1)]
        if np.isfinite(v).all(): sm[i] = np.mean(v)
    order = np.argsort(sm)
    picked = []
    for i in order:
        if not np.isfinite(sm[i]): continue
        if all(min(abs(i - j), 200 - abs(i - j)) > 8 for j in picked):
            picked.append(int(i))
        if len(picked) >= 6: break
    print("rank", rank, "tic", int(r.tic), "P", round(P, 3), "e", round(o.eccentricity, 3),
          "omega", round(o.arg_periastron, 1), "inc", r.inclination)
    print("  best dip phase", round(sd["phase"], 4), "width_bins", sd["width"], "depth", round(sd["depth"], 4),
          "conj phases", round(o.conj1_phase, 4), round(o.conj2_phase, 4))
    print("  top dips (phase, smoothed depth):",
          [(round(i / 200, 3), round(-sm[i], 4)) for i in picked])
    # binned profile around primary and around other conjunction
    coth = o.conj_other
    ci = int(round(coth * 200)) % 200
    print("  other conj", round(coth, 4), "bins around:",
          [(round(((ci + k) % 200) / 200, 3), round(float(-mean[(ci + k) % 200]), 4)
            if np.isfinite(mean[(ci + k) % 200]) else None) for k in range(-8, 9, 2)])
