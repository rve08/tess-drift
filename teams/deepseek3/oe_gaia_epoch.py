"""57-ds3-a: own Gaia DR4 EPOCH_PHOTOMETRY download for TIC 66033395."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
SID = 3085054603332984064


def main():
    dest = OUT / "EPOCH_PHOTOMETRY.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", dest.stat().st_size, flush=True)
    else:
        params = {"ID": str(SID), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY",
                  "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
        for attempt in range(6):
            try:
                t0 = time.time()
                r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                                 timeout=(30, 300))
                print("HTTP", r.status_code, len(r.content), r.content[:4], round(time.time() - t0, 1), flush=True)
                if r.ok and r.content[:2] == b"PK":
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    names = [n for n in z.namelist() if n.lower().endswith(".csv")]
                    print("zip csv:", names[:5], flush=True)
                    if names:
                        dest.write_bytes(z.read(names[0]))
                        break
                elif r.ok and len(r.content) > 1000:
                    dest.write_bytes(r.content)
                    break
                else:
                    print(r.text[:300], flush=True)
            except Exception as exc:  # noqa: BLE001
                print("retry", repr(exc)[:200], flush=True)
            time.sleep(5 * (attempt + 1))
    d = pd.read_csv(dest, comment="#")
    print("shape", d.shape, "columns", list(d.columns), flush=True)
    print(d.head(3).to_string(), flush=True)
    if "band" in d.columns:
        print("band counts", d.band.value_counts().to_dict(), flush=True)
    for c in ["time", "g_time", "bp_time", "rp_time"]:
        if c in d.columns:
            print(c, "range", d[c].min(), d[c].max(), flush=True)


if __name__ == "__main__":
    main()
