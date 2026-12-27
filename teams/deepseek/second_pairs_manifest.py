"""Build the SPOC 120-s LC manifest for the 28 second-pairs targets.

Streams the public TESS sector curl manifests (sectors 1..109), keeping only
the target TICs. At most five archive requests run at once.
"""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import re
import sys
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
TARGETS = TEAM / "second_pairs_targets.csv"
OUT = CACHE / "manifest.csv"
BASE = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh"
LINE_RE = re.compile(r"tess\S+-s(\d{4})-(\d{16})-\S+_lc\.fits")
MAX_SECTOR = 109


def fetch_sector(sector: int, tics: set[int]) -> list[dict]:
    url = BASE.format(s=sector)
    last = None
    for attempt in range(5):
        try:
            with requests.get(url, timeout=(15, 90), stream=True) as resp:
                resp.raise_for_status()
                rows = {}
                for line in resp.iter_lines(chunk_size=1 << 20):
                    if not line:
                        continue
                    txt = line.decode("utf-8", "replace").strip()
                    m = LINE_RE.search(txt)
                    if not m:
                        continue
                    tic = int(m.group(2))
                    if tic not in tics:
                        continue
                    fn = m.group(0)
                    rows[tic] = {
                        "tic": tic,
                        "sector": int(m.group(1)),
                        "filename": fn,
                        "uri": "mast:TESS/product/" + fn,
                        "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri="
                        + requests.utils.quote("mast:TESS/product/" + fn, safe=""),
                    }
            print(f"sector {sector:3d}: {len(rows):2d} target files", flush=True)
            return list(rows.values())
        except Exception as exc:
            last = exc
            time.sleep(2 ** attempt)
    print(f"sector {sector}: FAILED {last!r}", file=sys.stderr, flush=True)
    return []


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(TARGETS)
    tics = set(t.tic.astype(int))
    allrows: list[dict] = []
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        futs = {pool.submit(fetch_sector, s, tics): s for s in range(1, MAX_SECTOR + 1)}
        for fut in cf.as_completed(futs):
            allrows.extend(fut.result())
    allrows.sort(key=lambda r: (r["tic"], r["sector"], r["filename"]))
    pd.DataFrame(allrows).to_csv(OUT, index=False)
    have = sorted({r["tic"] for r in allrows})
    print(f"WROTE {OUT} rows={len(allrows)} tics={len(have)}/{len(tics)}")
    print("missing:", sorted(tics - set(have)))


if __name__ == "__main__":
    main()
