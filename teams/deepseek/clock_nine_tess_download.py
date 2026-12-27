"""Download the TESS-SPOC and QLP light curves for the nine clock targets."""
from __future__ import annotations
import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "clock_nine"
LC = CACHE / "lc"
LC.mkdir(parents=True, exist_ok=True)


def download(task):
    idx, url, dest = task
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 20000:
        return idx, "skip"
    tmp = dest.with_suffix(".part")
    last = None
    for k in range(4):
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
        except Exception as e:
            last = e
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(3 * (k + 1))
    return idx, f"failed {last!r}"


def main():
    d = pd.read_csv(CACHE / "tess_products_summary.csv")
    d = d[d.provenance.isin(["TESS-SPOC", "QLP"])].copy()
    d["dest"] = [str(LC / str(int(t)) / fn) for t, fn in zip(d.tic, d.filename)]
    d["url"] = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + d.dataURL.map(
        lambda u: requests.utils.quote(str(u), safe="")
    )
    tasks = [(i, r.url, r.dest) for i, r in d.iterrows()]
    print("files", len(tasks), flush=True)
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for idx, res in ex.map(download, tasks):
            print(idx, res, flush=True)
    d.to_csv(CACHE / "tess_lc_files.csv", index=False)


if __name__ == "__main__":
    main()
