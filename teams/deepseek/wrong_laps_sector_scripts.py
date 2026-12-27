"""65-ds-a: download the TESS sector SPOC 2-min LC manifest scripts (1..109), 3 at a time."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps" / "tess_scripts"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh"


def one(s: int):
    dest = OUT / f"tesscurl_sector_{s}_lc.sh"
    if dest.exists() and dest.stat().st_size > 1000:
        return "have"
    for k in range(4):
        try:
            r = requests.get(BASE.format(s=s), timeout=(15, 180))
            if r.status_code == 200 and len(r.content) > 1000:
                dest.write_bytes(r.content)
                return "ok"
            print("bad", s, r.status_code, len(r.content), flush=True)
        except Exception as exc:  # noqa: BLE001
            print("err", s, repr(exc)[:100], flush=True)
        time.sleep(2 + 2 * k)
    return "FAILED"


if __name__ == "__main__":
    sectors = list(range(1, 110))
    t0 = time.time()
    with cf.ThreadPoolExecutor(3) as ex:
        for i, res in enumerate(ex.map(one, sectors)):
            if i % 10 == 0:
                print(i, res, round(time.time() - t0, 1), flush=True)
    print("DONE", round(time.time() - t0, 1))
