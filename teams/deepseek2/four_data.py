"""QLP data loader for the four-lap job, with corrected QLP clocks."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "four"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time

COORD = {
    "470026602": (331.07145, 55.43534),
    "306768262": (107.88178, -15.56146),
    "11479549": (303.93791, 37.59866),
    "195335089": (313.72705, 39.84868),
}


def load(tic):
    ra, dec = COORD[tic]
    out = []
    for f in sorted((ROOT / tic).glob("*.fits")):
        h = fits.open(f)
        d = h[1].data
        cols = list(d.columns.names)
        sec = int(h[0].header["SECTOR"])
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d["SAP_FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        c = np.asarray(d["CADENCENO"], float)[m]
        # use the repaired clock for all QLP sectors (qlp_time works for all)
        t = np.asarray(true_time(sec, c, ra, dec), float)
        y = y[m]
        y = y / np.median(y)
        out.append(dict(sector=sec, t=t, y=y,
                        cadence=float(np.median(np.diff(t)) * 86400),
                        n=len(t), file=f.name))
    out.sort(key=lambda z: z["sector"])
    return out


if __name__ == "__main__":
    for tic in COORD:
        z = load(tic)
        print(tic, [(q["sector"], q["n"], round(q["cadence"])) for q in z])
