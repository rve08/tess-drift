"""Download SPOC 120 s TESS light curves for data/extended.csv.

Same products and 5-request cap as download.py. Writes a separate manifest
so the pilot cache index is left alone. Cached FITS files live in cache/tic_*.
"""
from __future__ import annotations

import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from astroquery.mast import Observations

from download import (
    CACHE,
    DOWNLOAD_URL,
    MAX_PARALLEL,
    download_one,
    looks_like_fits,
    local_path,
)

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
EXTENDED = PROJECT / "data" / "extended.csv"
MANIFEST = CACHE / "manifest_extended.csv"
QUERY_BATCH = 25


def load_extended():
    with EXTENDED.open(newline="") as f:
        return list(csv.DictReader(f))


def query_batch(tics):
    Observations.TIMEOUT = 180
    obs = Observations.query_criteria(
        obs_collection="TESS",
        target_name=tics,
        dataproduct_type="timeseries",
        provenance_name="SPOC",
    )
    rows = []
    for r in obs:
        url = str(r["dataURL"])
        if float(r["t_exptime"]) != 120.0:
            continue
        if not url.endswith("_lc.fits"):
            continue
        tic = str(r["target_name"]).strip()
        sector = int(r["sequence_number"])
        rows.append(
            {
                "tic": tic,
                "sector": sector,
                "exptime": 120,
                "obs_id": str(r["obs_id"]),
                "data_uri": url,
                "filename": url.rsplit("/", 1)[-1],
            }
        )
    return rows


def query_manifest(tics):
    rows = []
    for i in range(0, len(tics), QUERY_BATCH):
        batch = tics[i : i + QUERY_BATCH]
        print(f"query MAST {i + 1}-{i + len(batch)} / {len(tics)}", flush=True)
        rows.extend(query_batch(batch))
    rows.sort(key=lambda x: (int(x["tic"]), int(x["sector"])))
    CACHE.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=["tic", "sector", "exptime", "obs_id", "data_uri", "filename"]
        )
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    extended = load_extended()
    tics = [r["tic"] for r in extended]
    if MANIFEST.exists():
        with MANIFEST.open(newline="") as f:
            rows = list(csv.DictReader(f))
        print(f"loaded manifest: {len(rows)} LC files")
    else:
        print("querying MAST for SPOC 120 s light curves...")
        rows = query_manifest(tics)
        print(f"manifest: {len(rows)} LC files for {len({r['tic'] for r in rows})} stars")

    session = requests.Session()
    ok = cached = fail = 0
    failures = []
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
        futs = [pool.submit(download_one, row, session) for row in rows]
        for i, fut in enumerate(as_completed(futs), 1):
            tic, sector, status, err = fut.result()
            if status == "ok":
                ok += 1
            elif status == "cached":
                cached += 1
            else:
                fail += 1
                failures.append((tic, sector, err))
            if i % 50 == 0 or i == len(rows):
                print(f"  {i}/{len(rows)}  new={ok} cached={cached} fail={fail}", flush=True)

    fail_path = CACHE / "download_failures_extended.csv"
    with fail_path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tic", "sector", "reason"])
        w.writerows(failures)
    print(f"done: new={ok} cached={cached} fail={fail}")
    if failures:
        print(f"failures written to {fail_path}")


if __name__ == "__main__":
    main()
