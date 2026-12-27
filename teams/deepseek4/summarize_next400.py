"""Summarize ranks 301-700 after each search block, without touching job-61 outputs."""
import glob
import json
import os
import sys
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
lo = int(args[0]) if args else 301
hi = int(args[1]) if len(args) > 1 else 700
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str})
info["tic"] = info["tic"].str.replace(r"\.0$", "", regex=True)
info = info[info["rank"].between(lo, hi)]
rows, dips, status = [], [], []
for _, r in info.iterrows():
    tic = str(r.tic)
    p = os.path.join(TEAM, "results", tic + ".json")
    if not os.path.exists(p):
        status.append(dict(tic=tic, rank=int(r["rank"]), status="no_result"))
        continue
    q = json.load(open(p))
    status.append(dict(tic=tic, rank=int(r["rank"]), status=("fail:" + str(q.get("fail"))[:100] if q.get("fail") else "ok"),
                       n_sectors=q.get("nsec", 0), n_dips=len(q.get("dips", []))))
    for d in q.get("dips", []):
        dd = dict(d); dd["rank"] = int(r["rank"]); dd["group"] = "EDGE_NEXT"; dips.append(dd)
        if (d.get("z", 0) >= 6 and d.get("p_emp") is not None and d["p_emp"] <= 0.01
                and d.get("depth", 0) >= 0.003 and d.get("rep", 1) < 0.5):
            rows.append(dd)
D = pd.DataFrame(dips)
C = pd.DataFrame(rows)
D.to_csv(os.path.join(TEAM, f"next_400_dips_all_{lo}_{hi}.csv"), index=False)
C.to_csv(os.path.join(TEAM, f"next_400_candidates_{lo}_{hi}.csv"), index=False)
pd.DataFrame(status).to_csv(os.path.join(TEAM, f"next_400_status_{lo}_{hi}.csv"), index=False)
print("range", lo, hi, "searched", len(status), "all dips", len(D), "candidate dips", len(C),
      "candidate stars", C.tic.nunique() if len(C) else 0)
if len(C):
    g = C.groupby(["tic", "rank"], as_index=False).agg(n=("z", "size"), zmax=("z", "max"),
                                                        dmax=("depth", "max"), lmax=("L_h", "max"),
                                                        tmin=("t", "min"), tmax=("t", "max"))
    print(g.sort_values("zmax", ascending=False).to_string(index=False))
