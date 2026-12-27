"""57-ds3-b: download Gaia DR4 EPOCH_PHOTOMETRY for the 11 scan-angle candidates."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
C = TEAM / "cache" / "odd_eclipses"
OUT = C / "scanangle" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
s = pd.read_csv(C / "scanangle_sample.csv", dtype={"source_id": str})


def one(sid):
    dest = OUT / f"{sid}.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        return sid, "exists", dest.stat().st_size
    params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY",
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    for attempt in range(4):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            print(sid, r.status_code, len(r.content), r.content[:4], flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if names:
                    dest.write_bytes(z.read(names[0]))
                    return sid, "ok", dest.stat().st_size
            elif r.ok and len(r.content) > 500:
                dest.write_bytes(r.content)
                return sid, "ok-raw", dest.stat().st_size
        except Exception as exc:  # noqa: BLE001
            print("retry", sid, repr(exc)[:100], flush=True)
        time.sleep(4 * (attempt + 1))
    return sid, "FAILED", 0


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as ex:
        for x in ex.map(one, s.source_id.tolist()):
            print(x, flush=True)
