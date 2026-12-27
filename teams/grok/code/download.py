"""Download SPOC 120 s TESS light curves for the pilot sample.

Uses the MAST observation dataURL (already the LC FITS) so we never pull
target-pixel or DV products. At most 5 concurrent requests.
"""
from __future__ import annotations

import csv
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from astroquery.mast import Observations

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
CACHE = ROOT / "cache"
MANIFEST = CACHE / "manifest.csv"
PILOT = PROJECT / "data" / "pilot.csv"
MAX_PARALLEL = 5
DOWNLOAD_URL = "https://mast.stsci.edu/api/v0.1/Download/file?uri="


def load_pilot():
    with PILOT.open(newline="") as f:
        return list(csv.DictReader(f))


def query_manifest(tics):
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
    rows.sort(key=lambda x: (int(x["tic"]), x["sector"]))
    CACHE.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=["tic", "sector", "exptime", "obs_id", "data_uri", "filename"]
        )
        w.writeheader()
        w.writerows(rows)
    return rows


def local_path(row) -> Path:
    return CACHE / f"tic_{row['tic']}" / f"s{int(row['sector']):04d}_lc.fits"


def looks_like_fits(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            return f.read(6) == b"SIMPLE" and path.stat().st_size > 10000
    except OSError:
        return False


def download_one(row, session: requests.Session, retries=4):
    dest = local_path(row)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and looks_like_fits(dest):
        return row["tic"], row["sector"], "cached", None
    url = DOWNLOAD_URL + row["data_uri"]
    last_err = None
    tmp = dest.with_suffix(".part")
    for attempt in range(retries):
        try:
            with session.get(url, timeout=180, stream=True) as resp:
                resp.raise_for_status()
                with tmp.open("wb") as out:
                    for chunk in resp.iter_content(chunk_size=1 << 16):
                        if chunk:
                            out.write(chunk)
            if not looks_like_fits(tmp):
                raise RuntimeError("downloaded file is not a FITS light curve")
            tmp.replace(dest)
            return row["tic"], row["sector"], "ok", None
        except Exception as exc:  # noqa: BLE001 — record and retry
            last_err = str(exc)
            if tmp.exists():
                tmp.unlink()
            time.sleep(1.5 * (attempt + 1))
    return row["tic"], row["sector"], "fail", last_err


def main():
    pilot = load_pilot()
    tics = [r["tic"] for r in pilot]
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
                print(f"  {i}/{len(rows)}  new={ok} cached={cached} fail={fail}")

    fail_path = CACHE / "download_failures.csv"
    with fail_path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tic", "sector", "reason"])
        w.writerows(failures)
    print(f"done: new={ok} cached={cached} fail={fail}")
    if failures:
        print(f"failures written to {fail_path}")


if __name__ == "__main__":
    main()
