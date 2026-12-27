"""Tiny async ESA Gaia TAP client used by the standing-still search.

The synchronous endpoint is often at its 150-job limit.  This helper submits
one asynchronous ADQL query, polls it to completion, and writes the raw CSV.
"""
from __future__ import annotations

import argparse
import csv
import io
import pathlib
import sys
import time

import requests


BASE = "https://gea.esac.esa.int/tap-server/tap/async"


def query(sql: str, timeout_s: float = 3600.0, log=print) -> str:
    s = requests.Session()
    location = None
    last = None
    for attempt in range(30):
        try:
            r = s.post(
                BASE,
                data={
                    "REQUEST": "doQuery",
                    "LANG": "ADQL",
                    "FORMAT": "csv",
                    "PHASE": "RUN",
                    "QUERY": sql,
                },
                timeout=90,
                allow_redirects=False,
            )
            if r.status_code in (301, 302, 303, 307, 308):
                location = r.headers["Location"]
                break
            last = f"submit HTTP {r.status_code}: {r.text[:200]}"
        except Exception as exc:  # transient network errors
            last = repr(exc)[:200]
        log(f"TAP submit retry {attempt + 1}: {last}")
        time.sleep(min(8 + attempt * 2, 30))
    if location is None:
        raise RuntimeError(f"TAP submit failed: {last}")

    log(f"TAP job {location.rsplit('/', 1)[-1]}")
    start = time.time()
    phase = ""
    while time.time() - start < timeout_s:
        time.sleep(6)
        try:
            phase = s.get(location + "/phase", timeout=60).text.strip()
        except Exception as exc:
            log(f"phase poll: {repr(exc)[:120]}")
            continue
        if phase in ("COMPLETED", "ERROR", "ABORTED", "FAILED"):
            break
    else:
        raise TimeoutError(f"TAP job not complete after {timeout_s}s: {phase}")

    if phase != "COMPLETED":
        try:
            detail = s.get(location + "/error", timeout=60).text[:6000]
        except Exception:
            detail = "(could not fetch error text)"
        raise RuntimeError(f"TAP job {phase}: {detail}")

    for attempt in range(30):
        try:
            r = s.get(location + "/results/result", timeout=300)
            if r.ok and not r.text.lstrip().lower().startswith("<html"):
                return r.content.decode("utf-8-sig")
            log(f"TAP download retry {attempt + 1}: HTTP {r.status_code}")
        except Exception as exc:
            log(f"TAP download retry {attempt + 1}: {repr(exc)[:120]}")
        time.sleep(6)
    raise RuntimeError("TAP result download failed after retries")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sql-file", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    sql = pathlib.Path(args.sql_file).read_text(encoding="utf-8")
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = query(sql, log=lambda x: print(x))
    out.write_text(text, encoding="utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    print(f"wrote {out} bytes={out.stat().st_size} rows={len(rows)}")


if __name__ == "__main__":
    main()
