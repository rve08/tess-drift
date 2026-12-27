"""Load the chosen single-provenance TESS light curves for the tip sample."""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import numpy as np
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "tip"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time

SEL = json.loads((ROOT / "selection.json").read_text())
BY_TIC = {str(r["tic"]): r for r in SEL}
warnings.filterwarnings("ignore")


def load(tic):
    """Return list of sector dicts for the provenance chosen at selection."""
    row = BY_TIC[str(tic)]
    ra, dec = float(row["ra"]), float(row["dec"])
    out = []
    for f in sorted((ROOT / "light" / str(tic)).glob("*.fits")):
        h = fits.open(f)
        d = h[1].data
        sec = int(h[0].header["SECTOR"])
        cols = list(d.columns.names)
        if "PDCSAP_FLUX" in cols:
            prov = "TESS-SPOC" if "tess-spoc" in f.name else "SPOC"
        else:
            prov = "QLP"
        if prov != row["provenance"]:
            continue
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"], int)
        if prov == "QLP":
            y = np.asarray(d["SAP_FLUX"], float)
            m = np.isfinite(t) & np.isfinite(y) & (q == 0)
            c = np.asarray(d["CADENCENO"], float)[m]
            t = np.asarray(true_time(sec, c, ra, dec), float)
        else:
            y = np.asarray(d["PDCSAP_FLUX"], float)
            m = np.isfinite(t) & np.isfinite(y) & (q == 0)
            t = t[m]
        y = y[m]
        if len(t) < 50:
            continue
        y = y / np.median(y)
        out.append(dict(sector=sec, t=t, y=y, provenance=prov,
                        cadence=float(np.median(np.diff(t)) * 86400), n=len(t)))
    out.sort(key=lambda z: z["sector"])
    return out


if __name__ == "__main__":
    for tic in list(BY_TIC)[:5]:
        print(tic, BY_TIC[tic]["provenance"],
              [(q["sector"], q["n"], round(q["cadence"])) for q in load(tic)])
