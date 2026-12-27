"""Download Gaia DR4 epoch astrometry for the three job-44 targets."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "two_bodies" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TARGETS = {"351246771": 6442511009119203200,
           "380393525": 5804891636211140224,
           "130734172": 6157974270482214016}

for tic, sid in TARGETS.items():
    dest = OUT / f"{tic}_ASTROMETRY.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", tic, dest.stat().st_size, flush=True)
        continue
    params = {
        "ID": str(sid), "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": "EPOCH_ASTROMETRY", "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    for attempt in range(6):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            head = r.content[:4]
            print(tic, r.status_code, len(r.content), head, flush=True)
            if r.ok and head[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.lower().endswith(".csv")]
                print("members", names[:8], flush=True)
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, flush=True)
                    break
            elif r.ok and len(r.content) > 1000:
                dest.write_bytes(r.content)
                print("wrote raw", dest.name, dest.stat().st_size, flush=True)
                break
            else:
                print("bad", r.status_code, r.text[:200], flush=True)
        except Exception as exc:
            print("retry", tic, repr(exc)[:200], flush=True)
        time.sleep(4 * (attempt + 1))
