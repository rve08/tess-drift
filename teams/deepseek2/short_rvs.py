import io
import pathlib
import sys
import time
import zipfile

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "leads"
OUT.mkdir(parents=True, exist_ok=True)

for tic, sid in [("249892331", 452517621170612352), ("143603179", 6662483011927900928)]:
    for retr, name in [
        ("EPOCH_PARAMETERS_RVS_SINGLE", f"short_{tic}_RVS.csv"),
        ("EPOCH_ASTROMETRY", f"short_{tic}_ASTROMETRY.csv"),
    ]:
        dest = OUT / name
        if dest.exists() and dest.stat().st_size > 1000:
            print("exists", dest.name, dest.stat().st_size)
            continue
        for attempt in range(4):
            try:
                r = requests.get(
                    "https://gea.esac.esa.int/data-server/data",
                    params={
                        "ID": str(sid),
                        "RELEASE": "Gaia DR4",
                        "RETRIEVAL_TYPE": retr,
                        "FORMAT": "csv",
                        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
                    },
                    timeout=(30, 300),
                )
                print(tic, retr, r.status_code, len(r.content), r.content[:20])
                if r.ok and r.content[:2] == b"PK":
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    names = [n for n in z.namelist() if not n.endswith("/")]
                    csvs = [n for n in names if n.endswith(".csv")]
                    if csvs:
                        dest.write_bytes(z.read(csvs[0]))
                    for n in names:
                        (OUT / (dest.stem + "__" + pathlib.Path(n).name)).write_bytes(z.read(n))
                elif r.ok and len(r.content) > 1000:
                    dest.write_bytes(r.content)
                break
            except Exception as e:
                print("retry", repr(e)[:120])
                time.sleep(4 * (attempt + 1))
        if dest.exists():
            print("wrote", dest.name, dest.stat().st_size)

