"""37-ds2-b-kill-ten: Gaia DR4 single-star speeds alone (own code, reusing RULE_speeds_nine models)."""
import pathlib
import sys
import time

import numpy as np
import pandas as pd

import speeds9_fit as sf

TEAM = pathlib.Path(__file__).resolve().parent
sf.CACHE = TEAM / "cache" / "kill_ten"
sf.OUT = TEAM / "kill_ten_speeds.csv"

GAIA = {
    "51172131": "987186108294034560", "272082148": "2080432443944740992",
    "263306118": "5820330811008642560", "450338244": "1445773647822084352",
    "63219967": "3890176631331173376", "383190695": "3851755945549889664",
    "419472072": "1851500963259753856", "24077360": "1379241370296128768",
    "288549085": "3529538466688704640", "243569925": "1814186046872177792",
    "26271720": "6326203874565908224",
}
ORDER = ["51172131", "272082148", "263306118", "450338244", "63219967",
         "383190695", "419472072", "24077360", "288549085", "243569925", "26271720"]

if __name__ == "__main__":
    nshuf = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    only = sys.argv[2:] if len(sys.argv) > 2 else ORDER
    outfile = sf.OUT
    have = pd.read_csv(outfile) if outfile.exists() and outfile.stat().st_size > 0 else pd.DataFrame()
    rows = have.to_dict("records") if len(have) else []
    done = set(have.tic.astype(str)) if len(have) else set()
    for tic in only:
        if tic in done:
            print("already done", tic, flush=True); continue
        print("=== speeds", tic, "===", flush=True)
        q = sf.load_rv(tic)
        print("  n_valid", len(q), "span", float(q.t.max() - q.t.min()), flush=True)
        st = time.time()
        out, orbit, best, top = sf.fit_star(q, n_shuffle=nshuf, seed=20261226 + int(tic), do_refine=True)
        out["tic"] = tic
        out["gaia"] = GAIA[tic]
        out["elapsed_s"] = round(time.time() - st, 1)
        rows.append(out)
        pd.DataFrame(rows).to_csv(outfile, index=False)
        print("  saved", outfile.name, "rows", len(rows), "elapsed", round(time.time() - st, 1), flush=True)
