"""Find and download TESS HLSP light curves for TIC 158631654.

This star has no SPOC 120 s target-pixel light curves: MAST returns only
TESS-SPOC / QLP / TARS / CDIPS / TASOC FFI light curves (10 sectors).
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import pathlib
import sys
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
TIC = 158631654


def valid_fits(path: pathlib.Path) -> bool:
    try:
        if path.stat().st_size < 20_000:
            return False
        with open(path, "rb") as handle:
            head = handle.read(12000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION= 'BINTABLE'" in head
    except OSError:
        return False


def caom_query():
    url = "https://mast.stsci.edu/api/v0/invoke"
    filters = [
        {"paramName": "target_name", "values": [str(TIC)]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
    ]
    cols = (
        "obs_id,obs_collection,target_name,sequence_number,provenance_name,"
        "s_ra,s_dec,dataproduct_type,t_exptime,dataURL,obsid"
    )
    req = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "pagesize": 2000,
        "page": 1,
        "params": {"columns": cols, "filters": filters},
    }
    for attempt in range(4):
        try:
            r = requests.post(url, data={"request": json.dumps(req)}, timeout=180)
            r.raise_for_status()
            return pd.DataFrame(r.json()["data"])
        except Exception as exc:
            print("caom retry", repr(exc)[:120], flush=True)
            time.sleep(5)
    raise RuntimeError("CAOM query failed")


def download(tasks):
    outdir = CACHE / "lc"
    outdir.mkdir(exist_ok=True)

    def dl(task):
        fn, url, dest = task
        if valid_fits(dest):
            return "skip", ""
        tmp = dest.with_suffix(dest.suffix + ".part")
        last = ""
        for attempt in range(4):
            try:
                with requests.get(url, timeout=(20, 240), stream=True) as r:
                    r.raise_for_status()
                    size = 0
                    with open(tmp, "wb") as h:
                        for ch in r.iter_content(1 << 20):
                            if ch:
                                h.write(ch)
                                size += len(ch)
                if not valid_fits(tmp):
                    raise IOError(f"not a valid FITS ({size} bytes)")
                tmp.replace(dest)
                return "done", str(size)
            except Exception as e:
                last = f"{type(e).__name__}: {e}"
                tmp.unlink(missing_ok=True)
                time.sleep(2 * (attempt + 1))
        return "failed", last

    t0 = time.time()
    res = []
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for i, x in enumerate(pool.map(dl, tasks), 1):
            res.append(x)
            print(i, len(tasks), tasks[i - 1][0], x, round(time.time() - t0, 1), flush=True)
    return res


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "TESS-SPOC"
    if which == "query":
        df = caom_query()
        df.to_csv(CACHE / "mast_hlsp_products.csv", index=False)
        print(df.groupby(["provenance_name", "t_exptime"]).size())
        print(df[["provenance_name", "sequence_number", "t_exptime", "dataURL"]].to_string())
        return
    df = pd.read_csv(CACHE / "mast_hlsp_products.csv")
    provs = [x.strip() for x in which.split(",")]
    df = df[df["provenance_name"].isin(provs)].copy()
    df = df[df["dataURL"].astype(str).str.endswith((".fits", "_lc.fits", ".fits"))]
    print(df.groupby(["provenance_name", "t_exptime"]).size())
    tasks = []
    for _, r in df.iterrows():
        fn = str(r["dataURL"]).split("/")[-1]
        dest = CACHE / "lc" / fn
        url = (
            "https://mast.stsci.edu/api/v0.1/Download/file?uri="
            + requests.utils.quote(str(r["dataURL"]), safe="")
        )
        tasks.append((fn, url, dest))
    res = download(tasks)
    m = pd.DataFrame(tasks, columns=["filename", "url", "path"])
    m["status"] = [x[0] for x in res]
    m["detail"] = [x[1] for x in res]
    m["provenance_name"] = df["provenance_name"].to_numpy()
    m["sector"] = df["sequence_number"].to_numpy()
    m["t_exptime"] = df["t_exptime"].to_numpy()
    name = "download_status_" + "_".join(provs) + ".csv"
    m.to_csv(CACHE / name, index=False)
    print(m.status.value_counts().to_dict())


if __name__ == "__main__":
    main()
