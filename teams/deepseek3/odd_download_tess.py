"""Download one TESS light curve per required (TIC, sector) for the 89-star job."""
from __future__ import annotations

import concurrent.futures as cf
import pathlib
import time
import urllib.parse

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "tess"
OUT.mkdir(parents=True, exist_ok=True)

E = pd.read_csv(TEAM.parent / "claude" / "shared" / "check_long_eclipses_events.csv",
                dtype={"g": str, "tic": str})
E["tic_s"] = E["tic"].fillna("").str.replace(".0", "", regex=False)
d = pd.read_csv(TEAM / "cache" / "odd" / "mast_products.csv", dtype={"target_name": str})
d["sector"] = d["sequence_number"].astype(float)
d = d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])].copy()
d["priority"] = d.provenance_name.map({"SPOC": 0, "TESS-SPOC": 1, "QLP": 2})
d["cadence_rank"] = d.t_exptime.map(lambda x: -1 if x <= 200 else 0)
# per (target,sector) pick by priority then cadence (prefer shortest)
d = d.sort_values(["target_name", "sector", "priority", "cadence_rank", "t_exptime"])
best = d.drop_duplicates(["target_name", "sector"], keep="first")
needs = E[E.sector.notna()][["tic_s", "sector"]].drop_duplicates()
m = needs.merge(best, left_on=["tic_s", "sector"], right_on=["target_name", "sector"], how="left")
m.to_csv(TEAM / "cache" / "odd" / "tess_choices.csv", index=False)
print(m.groupby("provenance_name").size().to_string(), flush=True)
print("missing", m.dataURL.isna().sum(), flush=True)


def get(row):
    tic = str(row.tic_s)
    sec = int(row.sector)
    dest = OUT / f"{tic}_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 1000:
        return tic, sec, "exists", dest.stat().st_size
    uri = row.dataURL
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(uri, safe="")
    last = ""
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=180)
            if r.ok and r.content[:6] == b"SIMPLE":
                dest.write_bytes(r.content)
                return tic, sec, "saved", len(r.content)
            last = f"HTTP {r.status_code} {r.content[:40]!r}"
        except Exception as exc:
            last = repr(exc)[:120]
        time.sleep(3 * (attempt + 1))
    return tic, sec, "FAILED " + last, 0


if __name__ == "__main__":
    jobs = [r for _, r in m.iterrows() if pd.notna(r.dataURL)]
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for i, res in enumerate(ex.map(get, jobs)):
            print(i, res, round(time.time() - t0, 1), flush=True)
    print("done", round(time.time() - t0, 1), flush=True)
