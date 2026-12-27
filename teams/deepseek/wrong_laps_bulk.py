"""65-ds-a: download the two Gaia DR4 bulk tables (parquet shards) from the DR4 CDN.

3 concurrent downloads, skip verified files, resume-safe. Files go under
teams/deepseek/cache/wrong_laps/{eb,nss}_parquet/.
"""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import sys
import time

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
BASE = "https://gaia-dr4.eu-1.cdn77-storage.com/"

TABLES = {
    "eb": "Gaia/gdr4/Variability/VariEclipsingBinary/",
    "nss": "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/",
}


def file_list(prefix: str) -> list[tuple[str, int]]:
    r = requests.get(BASE + prefix + "_data_file_sizes.txt", timeout=120)
    r.raise_for_status()
    out = []
    for line in r.text.splitlines():
        if "\t" not in line:
            continue
        path, size = line.split("\t")
        path = path.lstrip("./")
        out.append((path, int(size)))
    return out


def one(args):
    url, dest, size = args
    if dest.exists() and dest.stat().st_size == size:
        return "have"
    for k in range(6):
        try:
            r = requests.get(url, timeout=(15, 180))
            if r.status_code == 200 and len(r.content) == size:
                tmp = dest.with_suffix(dest.suffix + ".part")
                tmp.write_bytes(r.content)
                tmp.replace(dest)
                return "ok"
            print("bad", r.status_code, len(r.content), size, dest.name, flush=True)
        except Exception as exc:  # noqa: BLE001
            print("err", repr(exc)[:120], dest.name, flush=True)
        time.sleep(2 + 2 * k)
    return "FAILED"


def download(key: str, base: str, workers: int = 3):
    d = OUT / f"{key}_parquet"
    d.mkdir(parents=True, exist_ok=True)
    files = file_list(base)
    jobs = []
    for path, size in files:
        # path looks like data/region=.../sector_.../file.parquet
        name = "__".join(path.replace("\\", "/").split("/")[1:])
        jobs.append((BASE + base + path, d / name, size))
    print(key, "files", len(jobs), "bytes", sum(j[2] for j in jobs), flush=True)
    t0 = time.time()
    done = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for res in ex.map(one, jobs):
            done += 1
            if done % 100 == 0:
                print(key, done, "/", len(jobs), round(time.time() - t0, 1), "s", flush=True)
    print(key, "DONE", done, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("eb", "both"):
        download("eb", TABLES["eb"])
    if which in ("nss", "both"):
        download("nss", TABLES["nss"])
