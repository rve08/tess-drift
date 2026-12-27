"""Download all QLP, TESS-SPOC and SPOC light curves of the six planet-claim stars."""
from __future__ import annotations

import collections
import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"
ROOT = OUT / "lc"

TICS = [253270207, 457579488, 123951716, 82893635, 139699256, 158330804]
PROVS = {"QLP", "TESS-SPOC", "SPOC"}


def valid(p: pathlib.Path) -> bool:
    try:
        if p.stat().st_size < 2000:
            return False
        with open(p, "rb") as h:
            head = h.read(12000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION" in head
    except OSError:
        return False


def main():
    d = pd.read_csv(OUT / "mast_products_all.csv", low_memory=False)
    d = d[d["tic"].isin(TICS)].copy()
    d = d[d["provenance_name"].isin(PROVS)].copy()
    url = d["dataURL"].astype(str)
    is_lc = url.str.endswith("_lc.fits") | url.str.endswith("_llc.fits") | url.str.contains("_lc.fits")
    # SPOC dataURL ends in _lc.fits; HLSP ends in _lc.fits or _llc.fits
    d = d[is_lc].copy()
    d = d.drop_duplicates("dataURL")
    d["filename"] = d["dataURL"].astype(str).str.split("/").str[-1]
    d["path"] = [str(ROOT / str(t) / f) for t, f in zip(d.tic, d.filename)]
    d.to_csv(OUT / "download_list.csv", index=False)
    print("tasks", len(d), flush=True)
    print(d.groupby(["tic", "provenance_name"]).size().to_string(), flush=True)

    tasks = list(d.itertuples(index=False))
    res = {}

    def dl(i, r):
        dest = pathlib.Path(r.path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if valid(dest):
            return i, "skip", ""
        tmp = dest.with_suffix(dest.suffix + ".part")
        last = ""
        u = str(r.dataURL)
        if not u.startswith("mast:"):
            u = "mast:" + u.split("/")[-1] if "/" not in u else u
        link = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(r.dataURL, safe="")
        for attempt in range(4):
            try:
                with requests.get(link, timeout=(20, 300), stream=True) as rr:
                    rr.raise_for_status()
                    with open(tmp, "wb") as h:
                        for ch in rr.iter_content(1 << 20):
                            if ch:
                                h.write(ch)
                if not valid(tmp):
                    raise IOError(f"not a FITS ({tmp.stat().st_size} bytes)")
                tmp.replace(dest)
                return i, "done", str(dest.stat().st_size)
            except Exception as exc:  # noqa: BLE001
                last = f"{type(exc).__name__}: {exc}"
                tmp.unlink(missing_ok=True)
                time.sleep(2 + 3 * attempt)
        return i, "failed", last

    t0 = time.time()
    status = ["?"] * len(tasks)
    detail = [""] * len(tasks)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(dl, i, r) for i, r in enumerate(tasks)]
        for k, fut in enumerate(cf.as_completed(futs), 1):
            i, s, de = fut.result()
            status[i] = s
            detail[i] = de
            if s != "skip" or k % 10 == 0:
                print(k, len(tasks), s, tasks[i].tic, tasks[i].filename[:60], de[:80],
                      round(time.time() - t0, 1), flush=True)
    d["status"] = status
    d["detail"] = detail
    d.to_csv(OUT / "download_status.csv", index=False)
    print(collections.Counter(status), round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
