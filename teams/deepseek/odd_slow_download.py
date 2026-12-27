"""68-ds-a: download chosen TESS light curves, 3 concurrent, top-N ranked stars only."""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import pathlib
import time
from collections import Counter

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"


def valid(path):
    try:
        p = pathlib.Path(path)
        if p.stat().st_size < 15000:
            return False
        with open(p, "rb") as h:
            return h.read(6) == b"SIMPLE"
    except OSError:
        return False


def download(row):
    dest = pathlib.Path(row["dest"])
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip"
    tmp = dest.with_suffix(dest.suffix + ".part")
    for k in range(5):
        try:
            with requests.get(row["url"], timeout=(15, 180), stream=True) as r:
                r.raise_for_status()
                n = 0
                with open(tmp, "wb") as h:
                    for ch in r.iter_content(1 << 20):
                        if ch:
                            h.write(ch)
                            n += len(ch)
            if not valid(tmp):
                raise IOError(f"bad FITS {n}")
            tmp.replace(dest)
            return "done"
        except Exception as exc:  # noqa: BLE001
            print("err", int(row["tic"]), row["sector"], repr(exc)[:120], flush=True)
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(2 + 2 * k)
    return "FAILED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=150)
    a = ap.parse_args()
    s = pd.read_csv(OUT / "odd_slow_sample300.csv")
    top = s.sort_values("rank_all").head(a.top)
    d = pd.read_csv(OUT / "lc_choice.csv")
    d = d[d.tic.isin(top.tic.astype(int))]
    tasks = d.to_dict("records")
    print("files", len(tasks), "stars", d.tic.nunique(), "of top", a.top, flush=True)
    t0 = time.time()
    c = Counter()
    with cf.ThreadPoolExecutor(3) as ex:
        for i, res in enumerate(ex.map(download, tasks)):
            c[res] += 1
            if (i + 1) % 100 == 0 or i == len(tasks) - 1:
                print(i + 1, "/", len(tasks), dict(c), round(time.time() - t0, 1), "s",
                      flush=True)
    print("DONE", dict(c), flush=True)


if __name__ == "__main__":
    main()
