"""Resumable Gaia DR4 DataLink download for the 194 VIMO stars.

Default: EPOCH_PHOTOMETRY for every star (raw CSVs + status JSON).
With --kind RVS / ASTROMETRY it downloads only the best-five list from
cache/gaia_194/best5.txt.  Concurrency is two workers so it can run
alongside the four-worker 41-ds-a download without saturating DataLink.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import pathlib
import threading
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"
URL = "https://gea.esac.esa.int/data-server/data"
LOCK = threading.Lock()
KINDS = {
    "PHOT": ("EPOCH_PHOTOMETRY", "phot"),
    "RVS": ("EPOCH_PARAMETERS_RVS_SINGLE", "rvs"),
    "ASTROMETRY": ("EPOCH_ASTROMETRY", "astrometry"),
}


def log(msg: str, path: pathlib.Path) -> None:
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg
    with LOCK:
        print(line, flush=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def valid(path: pathlib.Path) -> bool:
    if not path.exists() or path.stat().st_size < 50:
        return False
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:3000]
        if "solution_id" in head or "source_id" in head:
            return True
    except Exception:
        pass
    return False


def fetch(sid: str, retr: str, tag: str, logpath: pathlib.Path) -> str:
    out = ROOT / tag / "raw"
    statdir = ROOT / tag / "status"
    dest = out / f"{sid}.csv"
    status_path = statdir / f"{sid}.json"
    if valid(dest):
        status_path.write_text(json.dumps({"source_id": sid, "status": "cached",
                                           "bytes": dest.stat().st_size}))
        return "cached"
    if status_path.exists():
        try:
            if json.loads(status_path.read_text()).get("status") == "empty":
                return "cached_empty"
        except Exception:
            pass
    params = {
        "ID": sid, "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retr,
        "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD",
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
                    if b"solution_id" in raw[:2000] or b"source_id" in raw[:2000]:
                        tmp = dest.with_suffix(".csv.tmp")
                        tmp.write_bytes(raw)
                        tmp.replace(dest)
                        status_path.write_text(json.dumps(
                            {"source_id": sid, "status": "saved", "bytes": len(raw),
                             "seconds": round(time.time() - t0, 1), "attempt": attempt + 1}))
                        return "saved"
                    last = "zip csv lacks expected columns"
                else:
                    last = "zip has no csv"
            elif r.ok and (body[:20].lstrip().startswith(b"solution_id") or
                           body[:20].lstrip().startswith(b"source_id")):
                tmp = dest.with_suffix(".csv.tmp")
                tmp.write_bytes(body)
                tmp.replace(dest)
                status_path.write_text(json.dumps(
                    {"source_id": sid, "status": "saved", "bytes": len(body),
                     "seconds": round(time.time() - t0, 1), "attempt": attempt + 1}))
                return "saved"
            elif r.ok and len(body) < 100:
                status_path.write_text(json.dumps(
                    {"source_id": sid, "status": "empty", "bytes": len(body)}))
                return "empty"
            else:
                last = f"HTTP {r.status_code} {len(body)} {body[:80]!r}"
        except Exception as exc:
            last = repr(exc)[:250]
        log(f"RETRY {tag} {sid} attempt={attempt + 1} {last}", logpath)
        time.sleep(min(5 * (attempt + 1), 30))
    status_path.write_text(json.dumps({"source_id": sid, "status": "failed", "error": last}))
    log(f"FAILED {tag} {sid} {last}", logpath)
    return "failed"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=list(KINDS), default="PHOT")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    retr, tag = KINDS[args.kind]
    out = ROOT / tag / "raw"
    statdir = ROOT / tag / "status"
    out.mkdir(parents=True, exist_ok=True)
    statdir.mkdir(parents=True, exist_ok=True)
    logpath = ROOT / tag / "download.log"
    if args.kind == "PHOT":
        ids = pd.read_csv(ROOT / "vimo_orbits.csv", dtype={"source_id": str}).source_id.tolist()
    else:
        ids = [x.strip() for x in (ROOT / "best5.txt").read_text().splitlines() if x.strip()]
    log(f"START {tag} targets={len(ids)} workers={args.workers}", logpath)
    counts: dict[str, int] = {}
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(fetch, sid, retr, tag, logpath): sid for sid in ids}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            sid = futs[fut]
            try:
                s = fut.result()
            except Exception as exc:
                s = "worker_error " + repr(exc)[:120]
                log(f"WORKER_ERROR {sid} {s}", logpath)
            counts[s] = counts.get(s, 0) + 1
            if i % 10 == 0 or i == len(ids):
                log(f"PROGRESS {i}/{len(ids)} {counts}", logpath)
    log(f"DONE {counts}", logpath)


if __name__ == "__main__":
    main()
