"""Download the selected TESS products with at most 5 concurrent MAST requests."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
SEL = CACHE / "products_selected.csv"
FAIL = CACHE / "download_failures.csv"


def download(task):
    idx, url, dest = task
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 20000:
        try:
            with open(dest, "rb") as h:
                if h.read(6) == b"SIMPLE":
                    return idx, "skip"
        except Exception:
            pass
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = None
    for k in range(5):
        try:
            with requests.get(url, timeout=(15, 180), stream=True) as r:
                r.raise_for_status()
                n = 0
                with open(tmp, "wb") as h:
                    for ch in r.iter_content(1 << 20):
                        if ch:
                            h.write(ch)
                            n += len(ch)
            if n < 20000:
                raise IOError(f"short {n}")
            with open(tmp, "rb") as h:
                if h.read(6) != b"SIMPLE":
                    raise IOError("not FITS")
            tmp.replace(dest)
            return idx, "done"
        except Exception as exc:  # noqa: BLE001
            last = exc
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(3 * (k + 1))
    return idx, f"failed {last!r}"


def main():
    d = pd.read_csv(SEL)
    tasks = [(i, r.download_url, r.dest) for i, r in d.iterrows()]
    print("files", len(tasks), flush=True)
    fails = []
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for idx, res in ex.map(download, tasks):
            if res.startswith("failed"):
                fails.append({"idx": idx, "result": res})
                print(idx, res, flush=True)
            elif idx % 20 == 0 or res == "skip":
                print(idx, res, flush=True)
    pd.DataFrame(fails).to_csv(FAIL, index=False)
    print("FINISHED fails", len(fails), flush=True)


if __name__ == "__main__":
    main()
