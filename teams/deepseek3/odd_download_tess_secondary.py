"""Download extra TESS sectors that cover the known secondary phases (7 stars)."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time
import urllib.parse

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "tess"
OUT.mkdir(parents=True, exist_ok=True)

L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
R = pd.read_csv(TEAM / "odd_tess_events.csv", dtype={"tic_s": str})
m = pd.read_csv(TEAM / "cache" / "odd" / "mast_products.csv", dtype={"target_name": str})
m["sec"] = m.sequence_number.astype(float)
m = m[m.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])].copy()
m["btj0"] = m.t_min - 56999.5
m["btj1"] = m.t_max - 56999.5
evstars = set(R.tic_s)
need = []
for tic, grp in L[L.tic_s.isin(evstars)].groupby("tic_s"):
    r = grp.iloc[0]
    ph2 = r.second_phase
    if pd.isna(ph2):
        continue
    P = float(r.lap_d)
    T0 = float(r.eclipse_btjd)
    secs = m[m.target_name == tic][["sec", "btj0", "btj1"]].drop_duplicates("sec").sort_values("sec")
    have = set(pd.read_csv(TEAM / "cache" / "odd" / "tess_choices.csv", dtype={"tic_s": str})
               .query("dataURL == dataURL")["sector"].astype(int).tolist())
    for _, s in secs.iterrows():
        n0 = int(np.floor((s.btj0 - T0) / P)) - 1
        n1 = int(np.ceil((s.btj1 - T0) / P)) + 1
        ok = any(s.btj0 + 0.05 < T0 + n * P + ph2 * P < s.btj1 - 0.05 for n in range(n0, n1 + 1))
        if ok:
            need.append((tic, int(s.sec)))
need = sorted(set(need))
# drop already downloaded files
need = [(tic, sec) for tic, sec in need if not (OUT / f"{tic}_s{sec:04d}.fits").exists()]
print("need", len(need), need, flush=True)

best = (m.sort_values(["target_name", "sec", "provenance_name", "t_exptime"])
        .assign(prio=lambda d: d.provenance_name.map({"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}))
        .sort_values(["target_name", "sec", "prio", "t_exptime"])
        .drop_duplicates(["target_name", "sec"], keep="first"))
rows = []
for tic, sec in need:
    z = best[(best.target_name == tic) & (best.sec == sec)]
    if len(z):
        rows.append(z.iloc[0])
    else:
        print("no product", tic, sec, flush=True)
print("download rows", len(rows), flush=True)


def get(r):
    tic, sec = str(r["target_name"]), int(r["sec"])
    dest = OUT / f"{tic}_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 1000:
        return tic, sec, "exists"
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(str(r["dataURL"]), safe="")
    for attempt in range(4):
        try:
            rr = requests.get(url, timeout=180)
            if rr.ok and rr.content[:6] == b"SIMPLE":
                dest.write_bytes(rr.content)
                return tic, sec, "saved", len(rr.content)
        except Exception:
            pass
        time.sleep(3 * (attempt + 1))
    return tic, sec, "FAILED"


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(get, rows):
            print(res, flush=True)
