"""65-ds-a: download one best light curve per (tic, sector): SPOC > TESS-SPOC > QLP. 3 at a time."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
LC = OUT / "lc"
LC.mkdir(parents=True, exist_ok=True)
PRIO = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}


def choose():
    d = pd.read_csv(OUT / "tess_products_summary.csv")
    d["prio"] = d.provenance.map(PRIO).fillna(9)
    d = d.sort_values(["tic", "sector", "prio", "exptime"])
    d = d.groupby(["tic", "sector"], as_index=False).head(1).copy()
    d["dest"] = [str(LC / str(int(t)) / fn) for t, fn in zip(d.tic, d.filename)]
    d["url"] = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + d.dataURL.map(
        lambda u: requests.utils.quote(str(u), safe=""))
    d.to_csv(OUT / "lc_choice.csv", index=False)
    return d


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
            print("err", row["tic"], row["sector"], repr(exc)[:100], flush=True)
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(2 + 2 * k)
    return "FAILED"


def main():
    d = choose()
    tasks = d.to_dict("records")
    print("files", len(tasks), "stars", d.tic.nunique(), flush=True)
    t0 = time.time()
    from collections import Counter
    c = Counter()
    with cf.ThreadPoolExecutor(3) as ex:
        for i, res in enumerate(ex.map(download, tasks)):
            c[res] += 1
            if (i + 1) % 100 == 0 or i == len(tasks) - 1:
                print(i + 1, "/", len(tasks), dict(c), round(time.time() - t0, 1), "s", flush=True)
    print("DONE", dict(c), flush=True)


if __name__ == "__main__":
    main()
