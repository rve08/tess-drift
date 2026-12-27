"""Download Gaia DR4 per-visit RVS speeds and epoch astrometry for the nine speed leads.

DataLink, ID = Gaia DR4 source_id, RELEASE Gaia DR4.
Saves raw files in teams/deepseek2/cache/speeds9/.
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import pathlib
import time
import zipfile

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "speeds9"
OUT.mkdir(parents=True, exist_ok=True)

STARS = [
    ("63562828", "300608235676352512"),
    ("232530517", "1480984133313085824"),
    ("258090106", "1298281378502055296"),
    ("194386142", "379790149667277824"),
    ("49086824", "2939349074769032064"),
    ("241124870", "360074463074725120"),
    ("28006159", "1894125215132974080"),
    ("354158980", "406816763954160768"),
    ("39718089", "1011157007967734272"),
]

PRODUCTS = [
    ("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE"),
    ("EPOCH_ASTROMETRY", "ASTROMETRY"),
]


def fetch(tic, sid, retr, tag):
    dest = OUT / f"{tic}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", dest.name, dest.stat().st_size, flush=True)
        return
    params = {
        "ID": str(sid),
        "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": retr,
        "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    last = None
    for attempt in range(5):
        try:
            t0 = time.time()
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params, timeout=(30, 300))
            head = r.content[:4]
            print(tic, tag, r.status_code, len(r.content), head, round(time.time() - t0, 1), flush=True)
            if r.ok and head[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.endswith(".csv") or n.endswith(".CSV")]
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, "from", csvs[0], flush=True)
                    return
                print("zip without csv", names[:5], flush=True)
            elif r.ok and len(r.content) > 1000:
                dest.write_bytes(r.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True)
                return
            else:
                last = f"HTTP {r.status_code} {head!r} {r.content[:120]!r}"
        except Exception as exc:
            last = repr(exc)[:200]
        time.sleep(4 * (attempt + 1))
    print("FAILED", tic, tag, last, flush=True)


if __name__ == "__main__":
    jobs = [(tic, sid, retr, tag) for tic, sid in STARS for retr, tag in PRODUCTS]
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(lambda a: fetch(*a), jobs))
    print("done; files:", len(list(OUT.glob("*.csv"))), flush=True)
