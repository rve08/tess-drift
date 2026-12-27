"""Logged, sequential HTTP GETs for job 63-ds4-a (deepseek4)."""
import csv
import os
import time
from datetime import datetime, timezone
import requests

TEAM = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(TEAM, "second_dip_requests.csv")
COLS = ["utc", "service", "tic", "label", "method", "url", "status", "bytes", "rows", "note"]


def _count():
    if not os.path.exists(LOG):
        return 0
    with open(LOG, newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.DictReader(f))


def log_request(service, tic, label, method, url, status, data_len, rows="", note=""):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(dict(utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        service=service, tic=str(tic), label=label, method=method,
                        url=url, status=status, bytes=data_len, rows=rows, note=note))


def budget_left():
    # The three web_fetch discovery calls are counted conservatively.
    return 97 - _count()


def get(service, tic, label, url, method="GET", **kw):
    if budget_left() <= 0:
        raise RuntimeError("100-request budget exhausted")
    t0 = time.time()
    note = ""
    try:
        r = requests.request(method, url, timeout=kw.pop("timeout", (20, 120)), **kw)
        nrows = r.headers.get("X-Total-Count", "")
        log_request(service, tic, label, method, r.url, r.status_code, len(r.content), nrows,
                    "elapsed=%.2fs" % (time.time() - t0) + (" " + note if note else ""))
        return r
    except Exception as e:
        log_request(service, tic, label, method, url, "ERR", 0, "", repr(e)[:180])
        raise
