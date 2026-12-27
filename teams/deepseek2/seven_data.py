"""Load the best available TESS light curve per sector for the seven-lap job."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "seven"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time

TICS = ["309025182", "250119205", "140328928", "273919067", "278352276",
        "434452777", "190895730"]
QUAD = pd.read_csv(TEAM.parent / "claude" / "shared" / "quad_laps.csv")
COORD = {str(int(r.tic)): (float(r.ra), float(r.dec)) for _, r in QUAD.iterrows()
         if str(r.tic).split(".")[0] in TICS}


def load(tic, prefer=("SPOC", "TESS-SPOC", "QLP")):
    candidates = []
    for f in sorted((ROOT / tic).glob("*.fits")):
        h = fits.open(f)
        head = h[0].header
        cols = list(h[1].data.columns.names)
        if "PDCSAP_FLUX" in cols:
            prov = "SPOC" if "tess-spoc" not in f.name else "TESS-SPOC"
        else:
            prov = "TESS-SPOC" if "tess-spoc" in f.name else "QLP"
        candidates.append((int(head["SECTOR"]), prefer.index(prov) if prov in prefer else 99,
                           prov, f))
    # choose best provenance per sector
    bysec = {}
    for sec, rank, prov, f in candidates:
        if sec not in bysec or rank < bysec[sec][0]:
            bysec[sec] = (rank, prov, f)
    out = []
    for sec in sorted(bysec):
        rank, prov, f = bysec[sec]
        h = fits.open(f)
        d = h[1].data
        cols = list(d.columns.names)
        t = np.asarray(d["TIME"], float).copy()
        q = np.asarray(d["QUALITY"], int)
        if prov == "QLP":
            y = np.asarray(d["SAP_FLUX"], float)
            m = np.isfinite(t) & np.isfinite(y) & (q == 0)
            c = np.asarray(d["CADENCENO"], float)[m]
            ra, dec = COORD[tic]
            t = np.asarray(true_time(sec, c, ra, dec), float)
        else:
            y = np.asarray(d["PDCSAP_FLUX"], float)
            m = np.isfinite(t) & np.isfinite(y) & (q == 0)
            t = t[m]
        y = y[m]
        if len(t) < 30:
            continue
        y = y / np.median(y)
        out.append(dict(sector=sec, t=t, y=y, provenance=prov,
                        cadence=float(np.median(np.diff(t)) * 86400),
                        n=len(t), file=f.name))
    return out


if __name__ == "__main__":
    for tic in TICS:
        z = load(tic)
        print(tic, [(q["sector"], q["provenance"], q["n"], round(q["cadence"])) for q in z])
