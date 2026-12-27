"""Build the SPOC 2-minute light-curve manifest for the 100-star pilot.

The MAST CAOM query service was slow/unavailable during this run, so this
script uses the public TESS bulk-download shell manifests from the STScI
archive.  Each sector manifest is streamed and only lines belonging to pilot
TIC IDs are retained.  No light-curve measurements are made here.
"""

from __future__ import annotations

import concurrent.futures as cf
import csv
import pathlib
import re
import sys
import time

import pandas as pd
import requests


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
MANIFEST_DIR = CACHE / "manifests"
PILOT = ROOT / "data" / "pilot.csv"
OUT = CACHE / "manifest.csv"

MAX_SECTOR = 109
BASE = (
    "https://archive.stsci.edu/missions/tess/download_scripts/sector/"
    "tesscurl_sector_{sector}_lc.sh"
)
LINE_RE = re.compile(r"tess\S+-s(\d{4})-(\d{16})-\S+_lc\.fits")


def fetch_sector(sector: int, pilot_tics: set[int]) -> list[dict]:
    """Fetch one sector manifest with bounded retries and filter to pilot."""
    url = BASE.format(sector=sector)
    last = None
    for attempt in range(4):
        try:
            t0 = time.monotonic()
            with requests.get(url, timeout=(15, 90), stream=True) as response:
                response.raise_for_status()
                rows: dict[int, dict] = {}
                for line in response.iter_lines(chunk_size=1 << 20):
                    if not line:
                        continue
                    text = line.decode("utf-8", "replace").strip()
                    match = LINE_RE.search(text)
                    if not match:
                        continue
                    tic = int(match.group(2))
                    if tic not in pilot_tics:
                        continue
                    filename = match.group(0)
                    uri = f"mast:TESS/product/{filename}"
                    rows[tic] = {
                        "tic": tic,
                        "sector": int(match.group(1)),
                        "filename": filename,
                        "uri": uri,
                        "download_url": (
                            "https://mast.stsci.edu/api/v0.1/Download/file?uri="
                            + requests.utils.quote(uri, safe="")
                        ),
                    }
            elapsed = time.monotonic() - t0
            print(
                f"sector {sector:3d}: {len(rows):2d} pilot LC files "
                f"({elapsed:.1f} s)",
                flush=True,
            )
            return list(rows.values())
        except Exception as exc:  # retry transient network/HTTP errors
            last = exc
            wait = 2 ** attempt
            print(
                f"sector {sector:3d}: attempt {attempt + 1} failed: {exc!r}; "
                f"retrying in {wait}s",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(wait)
    raise RuntimeError(f"failed to fetch sector {sector}: {last!r}")


def main() -> None:
    CACHE.mkdir(exist_ok=True)
    MANIFEST_DIR.mkdir(exist_ok=True)
    pilot = pd.read_csv(PILOT, dtype={"tic": int})
    tics = set(pilot["tic"].astype(int))
    if len(tics) != len(pilot):
        raise SystemExit(f"expected {len(pilot)} unique TICs, got {len(tics)}")

    all_rows: list[dict] = []
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        futures = {
            pool.submit(fetch_sector, sector, tics): sector
            for sector in range(1, MAX_SECTOR + 1)
        }
        for future in cf.as_completed(futures):
            sector = futures[future]
            try:
                all_rows.extend(future.result())
            except Exception as exc:
                print(f"SECTOR {sector} FAILED: {exc}", file=sys.stderr, flush=True)

    all_rows.sort(key=lambda r: (r["tic"], r["sector"], r["filename"]))
    fields = ["tic", "sector", "filename", "uri", "download_url"]
    with open(OUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    have = {r["tic"] for r in all_rows}
    with open(CACHE / "manifest_missing_tics.txt", "w", encoding="utf-8") as handle:
        for tic in sorted(tics - have):
            handle.write(f"{tic}\n")
    print(
        f"WROTE {OUT} rows={len(all_rows)} tics={len(have)} "
        f"missing_tics={len(tics - have)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
