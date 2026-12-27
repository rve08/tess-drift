"""64-ds2-a: download Gaia DR4 epoch photometry for the 16 controls and the 175 new
P<300 d unsearched stars.  At most 3 stars per request, at most 5 requests at a time.
Resumable: zip per chunk in epoch_zip/c<firstid>.zip, extracted CSV epoch_csv/<id>.csv.
"""
from __future__ import annotations

import concurrent.futures as cf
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

CONTROLS = [270031882460719360, 4515264384911734016, 5329503318496519680, 5786621090154074240,
            5772491919057111424, 2073575717651114752, 2228101077501418240, 1870771652581668352,
            1849392443551822848, 2054971259344550528, 3057233935495286528, 5639580479597482112,
            4538147214732828032, 2058085351143518464, 3116700197246549632, 4973506334166805376]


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


def extract():
    n = 0
    for zf in sorted(ZIPD.glob("c*.zip")):
        try:
            with zipfile.ZipFile(zf) as z:
                for name in z.namelist():
                    if not name.lower().endswith(".csv"):
                        continue
                    data = z.read(name)
                    tmp = CSVD / "_tmp.csv"
                    tmp.write_bytes(data)
                    try:
                        x = pd.read_csv(tmp, nrows=2)
                        sid = str(int(x.source_id.iloc[0])) if "source_id" in x.columns else None
                    except Exception:
                        sid = None
                    if sid is None:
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
    return n


def main():
    d = pd.read_csv(OUT / "gaia_dates_1554.csv")
    search = d[d.P < 300].sort_values("P").gaia_dr4.astype("int64").tolist()
    missing_search = [i for i in search if not (CSVD / f"{i}.csv").exists()]
    missing_controls = [i for i in CONTROLS if not (CSVD / f"{i}.csv").exists()]
    print("search<300", len(search), "missing", len(missing_search), "controls missing", len(missing_controls), flush=True)
    allids = missing_controls + missing_search
    chunks = [allids[i:i + 3] for i in range(0, len(allids), 3)]
    print("chunks", len(chunks), flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        for i, res in enumerate(pool.map(get_chunk, chunks), 1):
            if i % 10 == 0 or res[0] != "skip":
                print(i, len(chunks), res, round(time.time() - t0, 1), flush=True)
    print("extracted", extract(), flush=True)
    # report which ids still missing
    still = [i for i in allids if not (CSVD / f"{i}.csv").exists()]
    print("still missing", len(still), still[:30], flush=True)


if __name__ == "__main__":
    main()
