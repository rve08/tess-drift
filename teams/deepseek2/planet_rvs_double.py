"""Download Gaia DR4 EPOCH_PARAMETERS_RVS_DOUBLE for the six stars (if present)."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim" / "gaia"
b = pd.read_csv(OUT / "best_source.csv")
DATA = "https://gea.esac.esa.int/data-server/data"

for _, r in b.iterrows():
    tic = int(r.tic)
    sid = int(r.source_id)
    dest = OUT / f"{tic}_RVS_DOUBLE.csv"
    if dest.exists() and dest.stat().st_size > 500:
        print("cached", dest.name, dest.stat().st_size, flush=True)
        continue
    params = {"ID": str(sid), "RELEASE": "Gaia DR4",
              "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_DOUBLE",
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    ok = False
    for attempt in range(3):
        try:
            rr = requests.get(DATA, params=params, timeout=(30, 600))
            print("double", tic, rr.status_code, len(rr.content), rr.content[:80], flush=True)
            if rr.ok and rr.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(rr.content))
                csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    ok = True
                    break
            elif rr.ok and rr.content[:20].startswith(b"solution_id"):
                dest.write_bytes(rr.content)
                ok = True
                break
        except Exception as exc:  # noqa: BLE001
            print("retry", tic, repr(exc)[:120], flush=True)
        time.sleep(5 * (attempt + 1))
    if dest.exists():
        dd = pd.read_csv(dest)
        print("double", tic, dd.shape, list(dd.columns)[:8], flush=True)
    else:
        print("NO DOUBLE", tic, flush=True)
