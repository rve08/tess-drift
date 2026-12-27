"""Download Gaia DR4 epoch RVS, astrometry and photometry for next-hidden targets."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_next_hidden" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
tic = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str, "gaia_id": str})
TARGETS = list(zip(tic.ID, tic.gaia_id))


def fetch(task):
    ticid, sid, retrieval, tag = task
    dest = OUT / f"{ticid}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 200:
        return ticid, tag, "exists", dest.stat().st_size
    params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retrieval,
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    last = None
    for attempt in range(5):
        try:
            t0 = time.time()
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if csvs:
                    data = z.read(csvs[0])
                    dest.write_bytes(data)
                    return ticid, tag, f"zip {round(time.time()-t0,1)}s", len(data)
                return ticid, tag, "zip-no-csv", 0
            if r.ok and len(r.content) > 200:
                dest.write_bytes(r.content)
                return ticid, tag, f"raw {round(time.time()-t0,1)}s", len(r.content)
            last = f"HTTP {r.status_code} {r.content[:80]!r}"
        except Exception as e:
            last = repr(e)[:120]
        time.sleep(4 * (attempt + 1))
    return ticid, tag, f"FAILED {last}", 0


if __name__ == "__main__":
    tasks = []
    for ticid, sid in TARGETS:
        for retrieval, tag in [("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE"),
                               ("EPOCH_ASTROMETRY", "ASTROMETRY"),
                               ("EPOCH_PHOTOMETRY", "PHOTOMETRY")]:
            tasks.append((ticid, sid, retrieval, tag))
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(fetch, tasks):
            print(res, flush=True)
    for ticid, _ in TARGETS:
        for tag in ["RVS_SINGLE", "ASTROMETRY", "PHOTOMETRY"]:
            p = OUT / f"{ticid}_{tag}.csv"
            if p.exists():
                d = pd.read_csv(p)
                print(ticid, tag, len(d), list(d.columns)[:8])
            else:
                print(ticid, tag, "MISSING")
