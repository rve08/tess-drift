"""51-ds3-a follow-up: own Gaia DR4 epoch astrometry + photometry downloads for
the five best right-measure candidates.
"""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "right_measure_194" / "followup" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)


def fetch(sid, retrieval, tag):
    dest = OUT / f"{sid}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 200:
        print("exists", dest.name, dest.stat().st_size, flush=True)
        return
    params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retrieval,
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    for attempt in range(6):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data",
                             params=params, timeout=(30, 300))
            print("fetch", sid, tag, r.status_code, len(r.content), r.content[:4], flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, flush=True)
                    return
            elif r.ok and len(r.content) > 200:
                dest.write_bytes(r.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True)
                return
            else:
                print("bad", r.status_code, r.text[:200], flush=True)
        except Exception as exc:
            print("retry", sid, tag, repr(exc)[:160], flush=True)
        time.sleep(4 * (attempt + 1))
    print("FAILED", sid, tag, flush=True)


if __name__ == "__main__":
    res = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str}).head(5)
    for sid in res.source_id:
        for retr, tag in [("EPOCH_PHOTOMETRY", "PHOTOMETRY"),
                          ("EPOCH_ASTROMETRY", "ASTROMETRY")]:
            fetch(sid, retr, tag)
