"""58-ds2-b: download Gaia DR4 epoch photometry (DataLink) for the top 400 usable stars.

At most 3 stars per request, at most 5 requests at a time.  Resumable: zips in
cache/triple_eclipses_gaia/epoch_zip/.  Extracted CSVs: epoch_csv/<gaia_id>.csv.
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
ZIPD = OUT / "epoch_zip"
CSVD = OUT / "epoch_csv"
ZIPD.mkdir(parents=True, exist_ok=True)
CSVD.mkdir(parents=True, exist_ok=True)
URL = "https://gea.esac.esa.int/data-server/data"
S = requests.Session()
S.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})


def get_chunk(chunk):
    ids = [str(x) for x in chunk]
    tag = ids[0]
    zf = ZIPD / f"c{tag}.zip"
    if zf.exists() and zf.stat().st_size > 500:
        return ("skip", len(ids), zf.stat().st_size)
    params = {"ID": ",".join("Gaia DR4 " + x for x in ids),
              "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "FORMAT": "CSV"}
    for attempt in range(4):
        try:
            r = S.get(URL, params=params, timeout=(60, 600))
            if r.status_code != 200:
                print("status", r.status_code, tag, flush=True)
                time.sleep(10 * (attempt + 1))
                continue
            zf.write_bytes(r.content)
            return ("done", len(ids), len(r.content))
        except Exception as exc:  # noqa: BLE001
            print("retry", tag, repr(exc)[:120], flush=True)
            time.sleep(8 * (attempt + 1))
    return ("failed", len(ids), 0)


def main():
    d = pd.read_csv(OUT / "top400_usable.csv")
    ids = d.gaia_dr4.astype("int64").tolist()
    chunks = [ids[i:i + 3] for i in range(0, len(ids), 3)]
    print("chunks", len(chunks), flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        for i, res in enumerate(pool.map(get_chunk, chunks), 1):
            if i % 10 == 0 or res[0] != "skip":
                print(i, len(chunks), res, round(time.time() - t0, 1), flush=True)
    # extract
    n = 0
    for zf in sorted(ZIPD.glob("c*.zip")):
        try:
            with zipfile.ZipFile(zf) as z:
                for name in z.namelist():
                    if not name.lower().endswith(".csv"):
                        continue
                    data = z.read(name)
                    # find the gaia id from the text
                    txt = data[:4000].decode("utf-8", "ignore")
                    sid = None
                    for line in txt.splitlines()[:5]:
                        pass
                    # simpler: parse columns after writing temp
                    tmp = CSVD / "_tmp.csv"
                    tmp.write_bytes(data)
                    try:
                        x = pd.read_csv(tmp, nrows=2)
                        if "source_id" in x.columns:
                            sid = str(int(x.source_id.iloc[0]))
                    except Exception:
                        pass
                    if sid is None:
                        # fallback: use name digits
                        sid = "".join(ch for ch in name if ch.isdigit()) or name
                    dest = CSVD / f"{sid}.csv"
                    if not dest.exists():
                        dest.write_bytes(data)
                        n += 1
            tmp = CSVD / "_tmp.csv"
            if tmp.exists():
                tmp.unlink()
        except Exception as exc:  # noqa: BLE001
            print("zip error", zf.name, repr(exc)[:120], flush=True)
    print("extracted", n, flush=True)


if __name__ == "__main__":
    main()
