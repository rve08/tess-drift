"""Download every remaining TESS sector needed to test phase 0.5 secondaries."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time
import urllib.parse

import numpy as np
import pandas as pd
import requests

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "tess"
T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})
R = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
m = pd.read_csv(TEAM / "cache" / "odd" / "mast_products.csv", dtype={"target_name": str})
m["sec"] = m.sequence_number.astype(float)
m = m[m.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"]) & ~m.dataURL.str.contains("dvt", na=False)].copy()
m["btj0"] = m.t_min - 56999.5
m["btj1"] = m.t_max - 56999.5
m["prio"] = m.provenance_name.map({"SPOC": 0, "TESS-SPOC": 1, "QLP": 2})
m = m.sort_values(["prio", "t_exptime"]).drop_duplicates(["target_name", "sec"], keep="first")

need = []
for tic in T[T.tess_events > 0].tic:
    tt = T[T.tic == tic].iloc[0]
    if pd.notna(tt.second_phase) or tt.extra_dips_n > 0:
        continue
    ev = R[R.tic_s == tic]
    P = float(tt.lap_d)
    c0 = float(ev.t0_fit.iloc[0])
    for _, s in m[m.target_name == tic][["sec", "btj0", "btj1"]].iterrows():
        n0 = int(np.floor((s.btj0 - c0) / P)) - 1
        n1 = int(np.ceil((s.btj1 - c0) / P)) + 1
        if any(s.btj0 + 0.02 < c0 + (n + 0.5) * P < s.btj1 - 0.02 for n in range(n0, n1 + 1)):
            f = OUT / f"{tic}_s{int(s.sec):04d}.fits"
            if not f.exists():
                need.append((tic, int(s.sec)))
need = sorted(set(need))
print("need", need, flush=True)
rows = []
for tic, sec in need:
    z = m[(m.target_name == tic) & (m.sec == sec)]
    if len(z):
        rows.append(z.iloc[0])
    else:
        print("no product", tic, sec)
print("rows", len(rows), flush=True)


def get(r):
    tic, sec = str(r.target_name), int(r.sec)
    dest = OUT / f"{tic}_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 1000:
        return tic, sec, "exists"
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(str(r.dataURL), safe="")
    for k in range(4):
        try:
            rr = requests.get(url, timeout=180)
            if rr.ok and rr.content[:6] == b"SIMPLE":
                dest.write_bytes(rr.content)
                return tic, sec, "saved", len(rr.content)
        except Exception:
            pass
        time.sleep(3 * (k + 1))
    return tic, sec, "FAILED"


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(get, rows):
            print(res, flush=True)
