import concurrent.futures as cf
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "leads"
ROOT.mkdir(parents=True, exist_ok=True)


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
for tic in ["238878215", "76748236"]:
    d = pd.read_csv(TEAM / "cache" / f"lead_{tic}_mast_products.csv")
    d = d[d.provenance_name.isin(["TESS-SPOC", "QLP"])].copy()
    d = d[d.dataURL.astype(str).str.endswith(("_lc.fits","_llc.fits"))]
    for _, r in d.iterrows():
        fn = r.dataURL.split("/")[-1]
        dest = ROOT / str(tic) / fn
        tasks.append((tic, r.provenance_name, int(r.sequence_number), float(r.t_exptime),
                      str(r.dataURL), fn, dest))
print("tasks", len(tasks))


def dl(task):
    tic, prov, sec, ex, uri, fn, dest = task
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip", ""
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
            return "done", str(dest.stat().st_size)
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
        if i % 10 == 0 or i == len(tasks) or x[0] == "failed":
            print(i, len(tasks), tasks[i - 1][0], tasks[i - 1][1], tasks[i - 1][2], x,
                  round(time.time() - t0, 1), flush=True)
m = pd.DataFrame(tasks, columns=["tic", "provenance", "sector", "exptime", "uri", "filename", "path"])
m["status"] = [x[0] for x in res]
m["detail"] = [x[1] for x in res]
m.to_csv(ROOT / "download_status.csv", index=False)
print(m.groupby(["tic", "provenance"]).size())
print(m.status.value_counts().to_dict())

