"""Download QLP and TESS-SPOC light curves for the 11 kill-ten TICs."""
import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "kill_ten" / "tess"
ROOT.mkdir(parents=True, exist_ok=True)
TICS = ["51172131", "272082148", "263306118", "450338244", "63219967",
        "383190695", "419472072", "24077360", "288549085", "243569925", "26271720"]
PROVS = ["QLP", "TESS-SPOC", "SPOC"]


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
    f = TEAM / "cache" / "kill_ten" / f"tess_{tic}_products.csv"
    if not f.exists():
        continue
    d = pd.read_csv(f, dtype={"target_name": str})
    d = d[d.provenance_name.isin(PROVS)].copy()
    d = d[d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))]
    for _, r in d.iterrows():
        fn = r.dataURL.split("/")[-1]
        dest = ROOT / tic / fn
        tasks.append((tic, str(r.provenance_name), int(r.sequence_number), str(r.dataURL), dest))

print("tasks", len(tasks), flush=True)


def dl(task):
    tic, prov, sec, uri, dest = task
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip", tic, prov, sec, ""
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(uri, safe="")
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for attempt in range(4):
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
            return "done", tic, prov, sec, str(dest.stat().st_size)
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            tmp.unlink(missing_ok=True)
            time.sleep(2 * (attempt + 1))
    return "failed", tic, prov, sec, last


t0 = time.time()
with cf.ThreadPoolExecutor(max_workers=5) as pool:
    for i, x in enumerate(pool.map(dl, tasks), 1):
        print(i, len(tasks), x, round(time.time() - t0, 1), flush=True)
