"""Raw-light pair/harmonic trap for the next-400 full-rule candidates."""
import glob
import os
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
args = __import__("sys").argv[1:]
lo, hi = (int(args[0]), int(args[1])) if len(args) >= 2 else (301, 400)
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str})
info["tic"] = info["tic"].str.replace(r"\.0$", "", regex=True)
info = info.set_index("tic")
C = pd.read_csv(os.path.join(TEAM, f"next_400_candidates_{lo}_{hi}.csv"), dtype={"tic": str})
rows = []
for _, ev in C.iterrows():
    tic = str(ev.tic)
    P = float(info.loc[tic, "pair_lap_d"])
    t0, L, depth = float(ev.t), float(ev.L_h) / 24, float(ev.depth)
    fs = sorted(glob.glob(os.path.join(TEAM, "lc", tic, "s*.npz")))
    rec = dict(tic=tic, rank=int(ev["rank"]), sector=int(ev.sector), t=t0, L_h=float(ev.L_h),
               depth=depth, z=float(ev.z), pair_lap_d=P)
    worst = 0.0
    for mul in [0.5, 1.0, 2.0]:
        Pt = P * mul
        ph0 = (t0 / Pt) % 1.0
        vals = []
        for f in fs:
            z = np.load(f)
            sec = int(z["sector"])
            if sec == int(ev.sector):
                continue
            tt, ff = z["t"].astype(float), z["flux"].astype(float)
            ph = (tt / Pt) % 1.0
            d = np.abs(((ph - ph0 + .5) % 1) - .5)
            k = d < .015
            if k.any():
                vals.append(np.median(ff[k]))
        med = float(np.median(vals)) if vals else np.nan
        rec[f"raw_at_phase_x{mul:g}"] = med
        if np.isfinite(med):
            worst = max(worst, 1.0 - med)
        rec[f"n_other_x{mul:g}"] = len(vals)
    rec["max_other_raw_drop"] = worst
    # A candidate is a pair/harmonic feature if the other sector raw dip is comparable.
    rec["pair_like"] = bool(worst > 0.45 * depth)
    rec["survives_pairtrap"] = not rec["pair_like"]
    rows.append(rec)
S = pd.DataFrame(rows)
S.to_csv(os.path.join(TEAM, f"next_400_pairtrap_{lo}_{hi}.csv"), index=False)
print(S[["tic", "rank", "sector", "z", "depth", "L_h", "max_other_raw_drop", "pair_like", "survives_pairtrap"]].to_string(index=False))
print("pair-like dips", int(S.pair_like.sum()), "surviving dips", int(S.survives_pairtrap.sum()),
      "surviving stars", S[S.survives_pairtrap].tic.nunique())
