"""Download every QLP light curve of the ten kill-the-eight TICs."""
import concurrent.futures as cf
import pathlib
import re
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_the_eight"
ROOT = OUT / "qlp"
ROOT.mkdir(parents=True, exist_ok=True)
TICS = ["207496306", "141621375", "331549024", "144767136", "137752520",
        "365680941", "462488564", "264218477", "307047854", "267897033"]


def valid(p):
    try:
        if p.stat().st_size < 20000:
            return False
        with open(p, "rb") as h:
            head = h.read(12000)
        return head.startswith(b"SIMPLE  =") and b"XTENSION= 'BINTABLE'" in head
    except OSError:
        return False


tasks = []
for tic in TICS:
    f = OUT / f"tess_{tic}_products.csv"
    d = pd.read_csv(f, dtype={"target_name": str})
    d = d[d.provenance_name == "QLP"].copy()
    d = d[d.obs_id.astype(str).str.startswith("hlsp_qlp")]
    for _, r in d.iterrows():
        sec = int(re.search(r"s(\d{4})", str(r.obs_id)).group(1))
        fn = str(r.dataURL).split("/")[-1]
        tasks.append((tic, sec, str(r.dataURL), ROOT / f"tic_{tic}" / fn))

print("tasks", len(tasks), flush=True)


def dl(task):
    tic, sec, uri, dest = task
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip", tic, sec, dest.stat().st_size, ""
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(uri, safe="")
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for attempt in range(5):
        try:
            with requests.get(url, timeout=(20, 240), stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as h:
                    for ch in r.iter_content(1 << 20):
                        if ch:
                            h.write(ch)
            if not valid(tmp):
                raise IOError("not FITS")
            tmp.replace(dest)
            return "done", tic, sec, dest.stat().st_size, ""
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            tmp.unlink(missing_ok=True)
            time.sleep(2 * (attempt + 1))
    return "failed", tic, sec, 0, last


t0 = time.time()
nd = nf = 0
with cf.ThreadPoolExecutor(max_workers=5) as pool:
    for i, x in enumerate(pool.map(dl, tasks), 1):
        if x[0] == "done":
            nd += 1
        if x[0] == "failed":
            nf += 1
        if x[0] != "skip":
            print(i, len(tasks), x, round(time.time() - t0, 1), flush=True)
print("done downloaded", nd, "failed", nf, "time", round(time.time() - t0, 1), flush=True)
