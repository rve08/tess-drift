"""Download Gaia DR4 epoch RVS and epoch photometry for the eight targets."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "new_hidden" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)

tic = pd.read_csv(TEAM / "cache" / "new_hidden" / "tic_info.csv", dtype={"GAIA": str, "ID": str})
resolved = {"152177726": "5383865857729655168", "373241833": "3294261566964506112"}
tic["gaia_id"] = [resolved.get(i, g) for i, g in zip(tic.ID, tic.GAIA)]
TARGETS = list(zip(tic.ID, tic.gaia_id))


def fetch(task):
    ticid, sid, retrieval, tag = task
    dest = OUT / f"{ticid}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 200:
        return ticid, tag, "exists", dest.stat().st_size
    params = {
        "ID": str(sid),
        "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": retrieval,
        "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    last = None
    for attempt in range(5):
        try:
            t0 = time.time()
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            head = r.content[:4]
            if r.ok and head[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.lower().endswith(".csv")]
                if csvs:
                    data = z.read(csvs[0])
                    dest.write_bytes(data)
                    return ticid, tag, f"zip {round(time.time()-t0,1)}s", len(data)
                # empty zip? write an empty marker
                return ticid, tag, "zip-no-csv", 0
            if r.ok and len(r.content) > 200:
                dest.write_bytes(r.content)
                return ticid, tag, f"raw {round(time.time()-t0,1)}s", len(r.content)
            last = f"HTTP {r.status_code} {r.content[:100]!r}"
        except Exception as e:
            last = repr(e)[:120]
        time.sleep(4 * (attempt + 1))
    return ticid, tag, f"FAILED {last}", 0


tasks = []
for ticid, sid in TARGETS:
    tasks.append((ticid, sid, "EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE"))
    tasks.append((ticid, sid, "EPOCH_PHOTOMETRY", "PHOTOMETRY"))
# also try RVS_DOUBLE for all in case a source has double-lined visits
for ticid, sid in TARGETS:
    tasks.append((ticid, sid, "EPOCH_PARAMETERS_RVS_DOUBLE", "RVS_DOUBLE"))

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(fetch, tasks):
            print(res, flush=True)
    for ticid, _ in TARGETS:
        for tag in ["RVS_SINGLE", "RVS_DOUBLE", "PHOTOMETRY"]:
            p = OUT / f"{ticid}_{tag}.csv"
            if p.exists():
                d = pd.read_csv(p)
                print(ticid, tag, len(d), list(d.columns)[:8])
            else:
                print(ticid, tag, "MISSING")
