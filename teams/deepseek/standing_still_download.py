"""Resumable DataLink download of Gaia DR4 single-star RVS speeds.

Reads cache/standing_still/standing_still_targets.csv (the best 200 plus
the separately labelled TIC 51172131 positive control), downloads raw
CSVs into cache/standing_still/rvs/raw/, and records one status JSON per
target so an interrupted run can be restarted without repeating work.
Concurrency is capped at four requests.
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import json
import pathlib
import sys
import threading
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "standing_still"
TARGETS = ROOT / "standing_still_targets.csv"
RAW = ROOT / "rvs" / "raw"
STATUS = ROOT / "rvs" / "status"
LOG = ROOT / "rvs" / "download.log"
LOCK = threading.Lock()
URL = "https://gea.esac.esa.int/data-server/data"


def log(msg: str) -> None:
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg
    with LOCK:
        print(line, flush=True)
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def valid(path: pathlib.Path) -> bool:
    if not path.exists() or path.stat().st_size < 100:
        return False
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:3000]
        return ("obs_time_rv" in head and "radial_velocity" in head)
    except Exception:
        return False


def fetch(row: dict) -> str:
    sid = str(row["source_id"])
    dest = RAW / f"{sid}.csv"
    status_path = STATUS / f"{sid}.json"
    if valid(dest):
        status = {"source_id": sid, "status": "cached", "bytes": dest.stat().st_size}
        status_path.write_text(json.dumps(status), encoding="utf-8")
        return "cached"
    if status_path.exists():
        try:
            old = json.loads(status_path.read_text())
            if old.get("status") == "empty":
                return "cached_empty"
        except Exception:
            pass

    params = {
        "ID": sid,
        "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_SINGLE",
        "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    last = ""
    for attempt in range(6):
        t0 = time.time()
        try:
            r = requests.get(URL, params=params, timeout=(30, 240))
            body = r.content
            if r.ok and body[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(body))
                names = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if names:
                    raw = z.read(names[0])
                    if b"obs_time_rv" in raw[:3000]:
                        tmp = dest.with_suffix(".csv.tmp")
                        tmp.write_bytes(raw)
                        tmp.replace(dest)
                        status = {"source_id": sid, "status": "saved",
                                  "bytes": len(raw), "seconds": round(time.time() - t0, 1),
                                  "attempt": attempt + 1, "kind": "zip"}
                        status_path.write_text(json.dumps(status), encoding="utf-8")
                        return "saved"
                    last = "zip lacks RVS columns"
                else:
                    last = "zip has no csv"
            elif r.ok and body[:20].lstrip().startswith(b"solution_id"):
                tmp = dest.with_suffix(".csv.tmp")
                tmp.write_bytes(body)
                tmp.replace(dest)
                status = {"source_id": sid, "status": "saved", "bytes": len(body),
                          "seconds": round(time.time() - t0, 1),
                          "attempt": attempt + 1, "kind": "csv"}
                status_path.write_text(json.dumps(status), encoding="utf-8")
                return "saved"
            elif r.ok and len(body) < 100:
                status = {"source_id": sid, "status": "empty", "bytes": len(body),
                          "attempt": attempt + 1}
                status_path.write_text(json.dumps(status), encoding="utf-8")
                return "empty"
            else:
                last = f"HTTP {r.status_code} {len(body)} {body[:80]!r}"
        except Exception as exc:
            last = repr(exc)[:250]
        log(f"RETRY {sid} attempt={attempt + 1} {last}")
        time.sleep(min(5 * (attempt + 1), 30))

    status = {"source_id": sid, "status": "failed", "error": last,
              "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    status_path.write_text(json.dumps(status), encoding="utf-8")
    log(f"FAILED {sid} {last}")
    return "failed"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    STATUS.mkdir(parents=True, exist_ok=True)
    targets = pd.read_csv(TARGETS, dtype={"source_id": str})
    rows = targets.to_dict("records")
    log(f"START targets={len(rows)} workers=4")
    counts: dict[str, int] = {}
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch, row): row for row in rows}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            row = futs[fut]
            try:
                status = fut.result()
            except Exception as exc:
                status = "worker_error " + repr(exc)[:150]
                log(f"WORKER_ERROR {row['source_id']} {status}")
            counts[status] = counts.get(status, 0) + 1
            if i % 10 == 0 or i == len(rows):
                log(f"PROGRESS {i}/{len(rows)} {counts}")
    log(f"DONE {counts}")


if __name__ == "__main__":
    main()
