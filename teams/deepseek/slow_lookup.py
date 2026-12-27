"""62-ds-b: bulk VizieR position lookups for the 83 slow eclipsers (checkpointed)."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import re
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "slow_lookup"
CACHE.mkdir(parents=True, exist_ok=True)
BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
CATS = {
    "vsx": "B/vsx/vsx",
    "asassn": "II/366/catv2021",
    "ztf": "J/ApJS/249/18",
    "gaia3eb": "I/358/veb",
    "gaia3orb": "I/357/tbooc",
    "villanova": "J/ApJS/258/16",
}

sample = pd.read_csv(TEAM / "slow_sample83.csv")
tic = pd.read_csv(TEAM / "cache" / "slow_tic.csv")
tic["ID"] = tic["ID"].astype(str)
coord = tic.set_index("ID")[["ra", "dec", "Tmag", "GAIAmag"]].to_dict("index")


def parse_tsv(text):
    lines = text.splitlines()
    # metadata columns (for reference), then table header line (not starting #), then units, then data
    rows = []
    header = None
    for i, l in enumerate(lines):
        if l.startswith("#") or not l.strip():
            continue
        if header is None:
            header = [x.strip() for x in l.split("\t")]
            continue
        if set(l.strip()) <= set("- "):
            continue
        vals = l.split("\t")
        vals = vals[:len(header)] + [None] * max(0, len(header) - len(vals))
        rows.append(vals)
    if header is None:
        return pd.DataFrame()
    return pd.DataFrame(rows, columns=header)


def one(task):
    key, cat, star = task
    tid = str(star.tic)
    c = coord[tid]
    dest = CACHE / key / f"{tid}.tsv"
    dest.parent.mkdir(exist_ok=True)
    if dest.exists() and dest.stat().st_size > 200:
        return key, tid, "cached"
    ok = False
    for k in range(4):
        try:
            r = requests.get(BASE, params={"-source": cat, "-c": f"{c['ra']:.6f}{c['dec']:+.6f}",
                                           "-c.rs": "5", "-out.max": "20"}, timeout=60)
            if r.status_code == 200:
                dest.write_text(r.text, encoding="utf-8")
                ok = True
                break
        except Exception:
            pass
        time.sleep(2 * (k + 1))
    return key, tid, "ok" if ok else "FAIL"


def main():
    tasks = [(k, cat, star) for k, cat in CATS.items() for _, star in sample.iterrows()]
    n = 0
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        for key, tid, status in pool.map(one, tasks):
            n += 1
            if n % 100 == 0 or status == "FAIL":
                print(n, len(tasks), key, tid, status, flush=True)
    print("done", n, flush=True)


if __name__ == "__main__":
    main()
