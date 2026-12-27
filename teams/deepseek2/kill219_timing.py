import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits

sys.path.insert(0, "teams/deepseek2")
import four_timing as ft
import four_timing2 as ft2

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "kill219"


def load_tess():
    secs = []
    for f in sorted(ROOT.glob("*tess-spoc*.fits")):
        h = fits.open(f)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d["PDCSAP_FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        y = y / np.median(y)
        secs.append(dict(sector=int(h[0].header["SECTOR"]), t=t, y=y,
                         provenance="TESS-SPOC", cadence=float(np.median(np.diff(t))*86400),
                         n=len(t)))
    secs.sort(key=lambda z: z["sector"])
    return secs


SPEC = {
    "A": dict(P=2.7178520192, c=[0.046, 0.536], otherP=14.976245,
              oc=[0.721, 0.184]),
    "B": dict(P=14.976245, c=[0.721, 0.184], otherP=2.7178520192,
              oc=[0.046, 0.536]),
}

if __name__ == "__main__":
    secs = load_tess()
    rows = []
    for lab, sp in SPEC.items():
        P, cs, PO, co = sp["P"], sp["c"], sp["otherP"], sp["oc"]
        for typ, c in zip(("p", "s"), cs):
            grid, vals, nt = ft.build_u_template(secs, P, c, PO, co)
            for z in secs:
                r = ft2.fit_shift(z, P, grid, vals, c, PO, co, 0.0)
                if r is None:
                    print(lab, typ, z["sector"], "NOFIT")
                    continue
                print(lab, typ, z["sector"], "delta %.6f err %.6f amp %.3f n %d" %
                      (r["delta"], r["err"], r["amp"], r["n"]))
                rows.append(dict(pair=lab, type=typ, sector=z["sector"],
                                 delta=r["delta"], err=r["err"], amp=r["amp"],
                                 rms=r["rms"], n=r["n"], tmid=float(np.median(z["t"]))))
    pd.DataFrame(rows).to_csv(TEAM / "kill219_shifts.csv", index=False)
