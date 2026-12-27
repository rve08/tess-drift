"""43-ds2-b: download Gaia DR4 EPOCH_PHOTOMETRY for the luminous sample.

Restartable: skips valid cached CSVs; logs all failures. Uses 100 concurrent
single-source DataLink requests (tested 100/100 in 36 s)."""
import concurrent.futures as cf
import io
import json
import os
import pathlib
import sys
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "more_giants"
RAW = ROOT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
LOG = ROOT / "download_log.jsonl"
URL = "https://gea.esac.esa.int/data-server/data"


def valid(p):
    try:
        if not p.exists() or p.stat().st_size < 500:
            return False
        with open(p, "rb") as h:
            head = h.read(2000)
        return b"g_obs_time" in head and b"g_flux" in head
    except OSError:
        return False


def get_one(sid):
    dest = RAW / f"{sid}.csv"
    if valid(dest):
        return sid, "ok", "cached"
    t0 = time.time()
    for attempt in range(4):
        try:
            r = requests.get(URL, params={"ID": str(sid), "RELEASE": "Gaia DR4",
                                          "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY",
                                          "FORMAT": "csv"}, timeout=(30, 300))
            dt = time.time() - t0
            if r.status_code == 200 and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if names:
                    data = z.read(names[0])
                    tmp = dest.with_suffix(".tmp")
                    tmp.write_bytes(data)
                    if valid(tmp):
                        tmp.replace(dest)
                        return sid, "ok", f"zip {dt:.1f}s"
                return sid, "failed", "zip without csv"
            if r.status_code == 200 and len(r.content) > 500:
                tmp = dest.with_suffix(".tmp")
                tmp.write_bytes(r.content)
                if valid(tmp):
                    tmp.replace(dest)
                    return sid, "ok", f"csv {dt:.1f}s"
                tmp.unlink(missing_ok=True)
                return sid, "failed", "200 but not csv"
            reason = f"HTTP {r.status_code} {r.text[:80]!r}"
        except Exception as exc:
            reason = repr(exc)[:150]
        time.sleep(3 + 5 * attempt)
    return sid, "failed", reason


def load_ids():
    pr = TEAM / "more_giants_priority_ids.csv"
    if pr.exists():
        try:
            dd = pd.read_csv(pr)
            return [int(x) for x in dd.source_id.dropna().unique()]
        except Exception:
            pass
    parts = sorted((ROOT / "sample_parts").glob("strip_*.csv"))
    ids = []
    seen = set()
    for f in parts:
        try:
            d = pd.read_csv(f, usecols=["source_id"])
        except Exception:
            continue
        for s in d.source_id.dropna().astype("int64").unique():
            if int(s) not in seen:
                seen.add(int(s)); ids.append(int(s))
    f = TEAM / "more_giants_sample.csv"
    if f.exists():
        try:
            d = pd.read_csv(f, usecols=["source_id"])
            for s in d.source_id.dropna().astype("int64").unique():
                if int(s) not in seen:
                    seen.add(int(s)); ids.append(int(s))
        except Exception:
            pass
    return ids


def main():
    ids = load_ids()
    todo = [s for s in ids if not valid(RAW / f"{s}.csv")]
    print("ids", len(ids), "valid cached", len(ids) - len(todo), "todo", len(todo), flush=True)
    t0 = time.time()
    n_ok = n_fail = 0
    workers = int(os.environ.get("MG_WORKERS", "100"))
    print("workers", workers, flush=True)
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(get_one, s): s for s in todo}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            try:
                sid, status, reason = fut.result()
            except Exception as exc:
                sid, status, reason = futs[fut], "failed", repr(exc)[:150]
            if status == "ok":
                n_ok += 1
            else:
                n_fail += 1
            with open(LOG, "a", encoding="utf-8") as h:
                h.write(json.dumps(dict(sid=int(sid), status=status, reason=reason,
                                        time=time.time())) + "\n")
            if i % 200 == 0 or status != "ok":
                print(i, "ok", n_ok, "fail", n_fail, "elapsed", round(time.time() - t0, 1),
                      sid, status, reason[:80], flush=True)
    print("DONE ok", n_ok, "fail", n_fail, "elapsed", round(time.time() - t0, 1), flush=True)
    # failed list
    fails = []
    for s in ids:
        if not valid(RAW / f"{s}.csv"):
            fails.append(s)
    pd.DataFrame({"source_id": fails, "reason": "download/validation failed; see download_log.jsonl"}).to_csv(
        TEAM / "more_giants_failed.csv", index=False)
    print("still missing", len(fails), flush=True)


if __name__ == "__main__":
    main()
