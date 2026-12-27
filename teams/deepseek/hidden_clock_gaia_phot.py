"""Gaia DR4 epoch photometry for the ten top average-clock leads."""
from __future__ import annotations
import concurrent.futures as cf
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "hidden_clock" / "gaia_phot"
OUT.mkdir(parents=True, exist_ok=True)
top = pd.read_csv(TEAM / "hidden_in_the_clock_top10.csv")


def valid(p):
    try:
        return p.stat().st_size > 300 and p.open("r", encoding="utf-8",
                                                 errors="replace").read(20).startswith("solution_id")
    except Exception:
        return False


def fetch(tic, sid):
    dest = OUT / f"{tic}_PHOTOMETRY.csv"
    if valid(dest):
        return "cached", tic, dest.stat().st_size
    params = {"ID": str(int(sid)), "RELEASE": "Gaia DR4",
              "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "FORMAT": "csv"}
    last = ""
    for k in range(5):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data",
                             params=params, timeout=(30, 300))
            if r.ok and r.text[:20].startswith("solution_id"):
                dest.write_text(r.text, encoding="utf-8")
                return "done", tic, len(r.content)
            last = f"HTTP {r.status_code} {r.text[:120]!r}"
        except Exception as e:
            last = repr(e)[:200]
        time.sleep(5 * (k + 1))
    return "failed", tic, last


if __name__ == "__main__":
    jobs = [(int(r.tic), int(r.source_id)) for _, r in top.iterrows()]
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(fetch, *j) for j in jobs]
        for i, f in enumerate(cf.as_completed(futs), 1):
            print(i, len(jobs), f.result(), round(time.time() - t0, 1), flush=True)
