"""Load the QLP light curves of the two short leads with the QLP clock repaired."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "short"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
try:
    from qlp_time import true_time
except Exception as exc:  # pragma: no cover
    true_time = None
    print("qlp_time import failed:", exc)

BAD_QLP = {14, 15, 80, 85, 100, 101, 102, 103, 104}

COORD = {
    "249892331": (38.45017796545986, 53.53555950044997),
    "143603179": (284.96366221314486, -47.196586311532776),
}


def load(tic, provenance="QLP", repair=True, sectors=None):
    out = []
    for f in sorted((ROOT / tic).glob("*.fits")):
        if provenance == "QLP" and "_qlp_" not in f.name:
            continue
        if provenance == "TESS-SPOC" and "tess-spoc" not in f.name:
            continue
        if provenance == "SPOC" and ("tess-spoc" in f.name or "_qlp_" in f.name):
            continue
        h = fits.open(f)
        d = h[1].data
        cols = list(d.columns.names)
        sec = int(h[0].header.get("SECTOR", 0))
        if sectors is not None and sec not in sectors:
            continue
        if provenance == "QLP":
            ycol = "SAP_FLUX" if "SAP_FLUX" in cols else "KSPSAP_FLUX"
        else:
            ycol = "PDCSAP_FLUX" if "PDCSAP_FLUX" in cols else "SAP_FLUX"
        t = np.asarray(d["TIME"], float).copy()
        y = np.asarray(d[ycol], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        if provenance == "QLP" and repair and sec in BAD_QLP and true_time is not None:
            c = np.asarray(d["CADENCENO"], float)[m]
            ra, dec = COORD[tic]
            t = np.asarray(true_time(sec, c, ra, dec), float)
        if len(t) < 30:
            continue
        y = y / np.median(y)
        out.append(dict(sector=sec, t=t, y=y,
                        cadence=float(np.median(np.diff(t)) * 86400),
                        provenance=provenance, file=f.name))
    out.sort(key=lambda z: z["sector"])
    return out


if __name__ == "__main__":
    for tic in ("249892331", "143603179"):
        for prov in ("QLP", "SPOC", "TESS-SPOC"):
            z = load(tic, prov)
            print(tic, prov, [(q["sector"], len(q["t"]), round(q["cadence"])) for q in z])
