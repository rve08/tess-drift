"""Download the TESS SPOC 2-minute light curves listed in cache/manifest.csv.

Raw FITS files are kept under cache/lc/<tic>/.  A small number of requests
(five workers) are made in parallel, honouring the MAST concurrency limit in
AGENTS.md.  Partial or unreadable files are retried and, if still bad, listed
in cache/download_failures.csv rather than silently accepted.
"""

from __future__ import annotations

import concurrent.futures as cf
import csv
import pathlib
import sys
import threading
import time

import pandas as pd
import requests


TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache"
MANIFEST = CACHE / "manifest.csv"
OUTDIR = CACHE / "lc"
FAILURES = CACHE / "download_failures.csv"
LOG = CACHE / "download.log"

MAX_WORKERS = 5
FIELDS = ["tic", "sector", "filename", "download_url"]

_print_lock = threading.Lock()
_counter = {"done": 0, "skipped": 0, "failed": 0, "total": 0}
_start = time.monotonic()


def log(message: str) -> None:
    with _print_lock:
        print(message, flush=True)
        with open(LOG, "a", encoding="utf-8") as handle:
            handle.write(message + "\n")


def valid_fits(path: pathlib.Path) -> bool:
    """Quick structural check without importing astropy in every worker."""
    try:
        if path.stat().st_size < 100_000:
            return False
        with open(path, "rb") as handle:
            head = handle.read(12000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION= 'BINTABLE'" in head
    except OSError:
        return False


def download_one(row: dict) -> tuple[str, str]:
    tic = int(row["tic"])
    filename = row["filename"]
    dest = OUTDIR / str(tic) / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid_fits(dest):
        return "skipped", ""
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for attempt in range(5):
        try:
            with requests.get(
                row["download_url"], timeout=(15, 90), stream=True
            ) as response:
                response.raise_for_status()
                expected = response.headers.get("Content-Length")
                expected_int = int(expected) if expected else None
                size = 0
                with open(tmp, "wb") as handle:
                    for chunk in response.iter_content(chunk_size=1 << 20):
                        if chunk:
                            handle.write(chunk)
                            size += len(chunk)
            if expected_int is not None and size != expected_int:
                raise IOError(f"short read {size}/{expected_int}")
            if not valid_fits(tmp):
                raise IOError(f"not a valid TESS LC FITS ({size} bytes)")
            tmp.replace(dest)
            return "done", ""
        except Exception as exc:
            last = f"{type(exc).__name__}: {exc}"
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(1.5 * (attempt + 1))
    return "failed", last


def worker(row: dict) -> tuple[dict, str, str]:
    result, reason = download_one(row)
    with _print_lock:
        _counter[result] += 1
        n = _counter["done"] + _counter["skipped"] + _counter["failed"]
        if n % 20 == 0 or result == "failed" or n == _counter["total"]:
            elapsed = time.monotonic() - _start
            print(
                f"[{n:4d}/{_counter['total']}] done={_counter['done']} "
                f"skipped={_counter['skipped']} failed={_counter['failed']} "
                f"elapsed={elapsed:.0f}s",
                flush=True,
            )
    return row, result, reason


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    rows = pd.read_csv(MANIFEST).to_dict("records")
    _counter["total"] = len(rows)
    open(LOG, "w", encoding="utf-8").close()
    log(f"Downloading {len(rows)} light curves with {MAX_WORKERS} workers")
    failures: list[dict] = []
    with cf.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for row, result, reason in pool.map(worker, rows):
            if result == "failed":
                failures.append(
                    {
                        "tic": row["tic"],
                        "sector": row["sector"],
                        "filename": row["filename"],
                        "reason": reason,
                    }
                )
    with open(FAILURES, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["tic", "sector", "filename", "reason"]
        )
        writer.writeheader()
        writer.writerows(failures)
    log(
        f"FINISHED done={_counter['done']} skipped={_counter['skipped']} "
        f"failed={_counter['failed']} elapsed={time.monotonic() - _start:.0f}s"
    )


if __name__ == "__main__":
    main()
