"""Find the TESS sectors of the two targets by scanning the STScI bulk-download scripts."""
from __future__ import annotations
import concurrent.futures as cf
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_more"
TICS = {"170740143": "0000000170740143", "396654438": "0000000396654438"}
URL = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh"


def check(s):
    try:
        r = requests.get(URL.format(s=s), timeout=120)
        if r.status_code != 200:
            return s, [], r.status_code
        hits = []
        for k, pat in TICS.items():
            if pat in r.text:
                for line in r.text.splitlines():
                    if pat in line:
                        hits.append((k, s, line.strip()))
        return s, hits, 200
    except Exception as e:
        return s, [], repr(e)[:120]


def main():
    t0 = time.time()
    rows = []
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for s, hits, status in ex.map(check, range(1, 121)):
            for k, sec, line in hits:
                rows.append(dict(tic=int(k), sector=sec, line=line))
                print("HIT", k, "sector", sec, line[-100:], flush=True)
            if s % 10 == 0:
                print("scanned", s, "hits", len(rows), round(time.time() - t0, 1), flush=True)
    pd.DataFrame(rows).to_csv(OUT / "sector_hits_lc.csv", index=False)
    print("done", len(rows), round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
