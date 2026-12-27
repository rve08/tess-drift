"""48-ds2-0: Gaia DR4 EPOCH_PHOTOMETRY for the two targets (supporting check)."""
from __future__ import annotations
import pathlib, time, sys
import pandas as pd
ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
OUT = ROOT / "gaia"; OUT.mkdir(parents=True, exist_ok=True)
STARS = {"349202681": "5615836663438325632", "453535118": "6064520386343724032"}
import requests
for tic, sid in STARS.items():
    dest = OUT / f"gaia_epoch_phot_{tic}.csv"
    if dest.exists() and dest.stat().st_size > 300:
        print("have", dest, dest.stat().st_size); continue
    params = {"ID": sid, "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "FORMAT": "csv"}
    ok = False
    for attempt in range(2):
        t0 = time.time()
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params, timeout=(30, 180))
            print(tic, r.status_code, len(r.content), round(time.time() - t0, 1), r.text[:100].replace("\n", " "), flush=True)
            if r.ok and r.text[:20].startswith("solution_id"):
                dest.write_text(r.text, encoding="utf-8"); ok = True; break
        except Exception as e:
            print(tic, "ERR", repr(e)[:200], round(time.time() - t0, 1), flush=True)
        time.sleep(5)
    if dest.exists():
        d = pd.read_csv(dest)
        print("  saved rows", len(d), "cols", list(d.columns)[:30])
        print(d.head(3).to_string()[:1200])
    else:
        print("  no Gaia epoch photometry obtained for", tic)
