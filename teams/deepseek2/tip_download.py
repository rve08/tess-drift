import concurrent.futures as cf
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "tip" / "light"
ROOT.mkdir(parents=True, exist_ok=True)
SEL = json.loads((TEAM / "cache" / "tip" / "selection.json").read_text())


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
for row in SEL:
    for p in row["products"]:
        fn = p["dataURL"].split("/")[-1]
        tasks.append((row["tic"], row["provenance"], int(p["sector"]), p["dataURL"],
                      ROOT / str(row["tic"]) / fn))
print("tasks", len(tasks), "stars", len(SEL), flush=True)


def dl(t):
    tic, prov, sec, uri, dest = t
    dest.parent.mkdir(parents=True, exist_ok=True)
    if valid(dest):
        return "skip", ""
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(uri, safe="")
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = ""
    for a in range(3):
        try:
            with requests.get(url, timeout=(20, 180), stream=True) as r:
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
            time.sleep(1 + a)
    return "failed", last


t0 = time.time()
res = []
with cf.ThreadPoolExecutor(max_workers=4) as pool:
    for i, r in enumerate(pool.map(dl, tasks), 1):
        res.append(r)
        if i % 25 == 0 or r[0] != "done":
            print(i, len(tasks), tasks[i - 1][0], tasks[i - 1][2], r, round(time.time() - t0, 1),
                  flush=True)
df = pd.DataFrame(tasks, columns=["tic", "provenance", "sector", "uri", "path"])
df["status"] = [x[0] for x in res]
df["detail"] = [x[1] for x in res]
df.to_csv(TEAM / "cache" / "tip" / "download_status.csv", index=False)
print(df.status.value_counts().to_dict(), "stars", df.tic.nunique())
