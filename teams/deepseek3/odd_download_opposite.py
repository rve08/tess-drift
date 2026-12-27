"""Download TESS sectors that cover phase 0.5 for candidate stars (218256281, 240190091, 370628806, 421786453)."""
import pathlib
import time
import urllib.parse

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "tess"
L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv", dtype={"gaia_dr4": str, "tic": str})
m = pd.read_csv(TEAM / "cache" / "odd" / "mast_products.csv", dtype={"target_name": str})
m["sec"] = m.sequence_number.astype(float)
m["btj0"] = m.t_min - 56999.5
m["btj1"] = m.t_max - 56999.5
m = m[m.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"]) & ~m.dataURL.str.contains("dvt", na=False)].copy()
m["prio"] = m.provenance_name.map({"SPOC": 0, "TESS-SPOC": 1, "QLP": 2})
m = m.sort_values(["prio", "t_exptime"])
pairs = [("218256281", 104), ("240190091", 41), ("370628806", 38), ("421786453", 56), ("421786453", 77)]
for tic, sec in pairs:
    if (OUT / f"{tic}_s{sec:04d}.fits").exists():
        print("exists", tic, sec)
        continue
    z = m[(m.target_name == tic) & (m.sec == sec)]
    if len(z) == 0:
        print("no product", tic, sec)
        continue
    r = z.iloc[0]
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(str(r.dataURL), safe="")
    ok = False
    for attempt in range(4):
        try:
            rr = requests.get(url, timeout=180)
            if rr.ok and rr.content[:6] == b"SIMPLE":
                dest = OUT / f"{tic}_s{sec:04d}.fits"
                dest.write_bytes(rr.content)
                print("saved", dest.name, r.provenance_name, r.t_exptime, len(rr.content), flush=True)
                ok = True
                break
        except Exception as e:
            print("err", e)
        time.sleep(3 * (attempt + 1))
    if not ok:
        print("FAILED", tic, sec)
