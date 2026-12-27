import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "darkdisc" / "epoch"
OUT.mkdir(parents=True, exist_ok=True)
D = pd.read_csv(TEAM / "cache" / "darkdisc" / "sieve_sigrel02.csv")
IDS = [str(int(x)) for x in D.source_id]
BASE = "https://gea.esac.esa.int/data-server/data"


def get(sid):
    f = OUT / f"{sid}.csv"
    if f.exists() and f.stat().st_size > 200:
        return "skip", sid
    url = f"{BASE}?ID={sid}&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV"
    for k in range(3):
        try:
            r = requests.get(url, timeout=(15, 90))
            if r.status_code == 200 and r.text.startswith("solution_id"):
                f.write_text(r.text)
                return "done", sid
        except Exception:
            pass
        time.sleep(1 + k)
    return "failed", sid


if __name__ == "__main__":
    print("tasks", len(IDS), flush=True)
    t0 = time.time()
    counts = {}
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for i, (st, sid) in enumerate(pool.map(get, IDS), 1):
            counts[st] = counts.get(st, 0) + 1
            if i % 50 == 0 or st == "failed":
                print(i, len(IDS), st, sid, round(time.time() - t0, 1), counts, flush=True)
    print("FINAL", counts)
