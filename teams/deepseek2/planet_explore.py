"""Exploration of the six stars: fold each clean sector on the paper period."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

PAPER = {
    253270207: 6.106,
    457579488: 14.6925,
    123951716: 23.1065,
    82893635: 28.5504,
    139699256: 5.952,
    158330804: 11.355,
}
BAD = {14, 15, 80, 85, 99, 100, 101, 102, 103, 104, 105}
PROVS = ("SPOC", "TESS-SPOC", "QLP")
RA = {}
DEC = {}


def setup():
    d = pd.read_csv(OUT / "mast_products_all.csv")
    for t, g in d.groupby("tic"):
        RA[int(t)] = float(g.s_ra.iloc[0])
        DEC[int(t)] = float(g.s_dec.iloc[0])


def read_lc(tic, sec, prov, repair=True):
    fn = {
        "SPOC": f"*spoc*tess_phot_*s{sec:04d}_tess_v1_lc.fits",
    }
    import glob

    if prov == "SPOC":
        cand = [f for f in glob.glob(str(OUT / "lc" / str(tic) / "*_lc.fits"))
                if ("tess-spoc" not in f) and ("qlp" not in f) and (f"-s{sec:04d}-" in f)]
    elif prov == "TESS-SPOC":
        cand = glob.glob(str(OUT / "lc" / str(tic) / f"hlsp_tess-spoc_tess_phot_{tic:016d}-s{sec:04d}_tess_v1_lc.fits"))
    else:
        cand = glob.glob(str(OUT / "lc" / str(tic) / f"hlsp_qlp*tess_ffi_s{sec:04d}-*_llc.fits"))
    if not cand:
        return None
    f = cand[0]
    h = fits.open(f)
    d = h[1].data
    cols = list(d.columns.names)
    t = np.asarray(d["TIME"], float)
    if prov == "QLP":
        y = np.asarray(d["SAP_FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        if repair and sec in BAD:
            c = np.asarray(d["CADENCENO"], float)
            t = np.asarray(true_time(sec, c, RA[tic], DEC[tic]), float)
    else:
        y = np.asarray(d["PDCSAP_FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
    t, y = t[m], y[m]
    h.close()
    return dict(tic=tic, sector=sec, prov=prov, t=t, y=y / np.median(y), file=f)


def clean_sectors(tic):
    """Pick the cleanest provenance per sector: SPOC > TESS-SPOC > QLP."""
    import glob

    import re

    files = sorted(glob.glob(str(OUT / "lc" / str(tic) / "*.fits")))
    files = [f for f in files if f.endswith("_lc.fits") or f.endswith("_llc.fits")]
    by = {}
    for f in files:
        base = pathlib.Path(f).name
        if "tess-spoc" in base:
            p = "TESS-SPOC"
            sec = int(re.search(r"-s(\d{4})_", base).group(1))
        elif "qlp" in base:
            p = "QLP"
            sec = int(re.search(r"_s(\d{4})-", base).group(1))
        else:
            p = "SPOC"
            sec = int(re.search(r"-s(\d{4})-", base).group(1))
        by.setdefault(sec, {})[p] = f
    out = []
    for sec in sorted(by):
        for p in PROVS:
            if p in by[sec]:
                out.append((sec, p))
                break
    return out


if __name__ == "__main__":
    setup()
    for tic in PAPER:
        print("=====", tic, "P0", PAPER[tic], "clean:", [(s, p) for s, p in clean_sectors(tic)])
        for sec, prov in clean_sectors(tic):
            z = read_lc(tic, sec, prov)
            t, y = z["t"], z["y"]
            P0 = PAPER[tic]
            ph = (t / P0) % 1.0
            nb = 250
            idx = np.minimum((ph * nb).astype(int), nb - 1)
            med = np.array([np.median(y[idx == k]) if np.sum(idx == k) > 2 else np.nan for k in range(nb)])
            k = np.nanargmin(med)
            # second dip: exclude +/- 0.15 in phase around the first
            dd = np.abs(((np.arange(nb) - k + nb / 2) % nb) - nb / 2) / nb
            med2 = med.copy(); med2[dd < 0.15] = np.nan
            k2 = np.nanargmin(med2)
            print(f"  s{sec:<3} {prov:9s} n={len(t):5d} cad={np.median(np.diff(t))*86400:6.0f} "
                  f"min1 ph={k/nb:.4f} y={med[k]:.4f}  min2 ph={k2/nb:.4f} y={med2[k2]:.4f} "
                  f"span={t.max()-t.min():.1f}")
