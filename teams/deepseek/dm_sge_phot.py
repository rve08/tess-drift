"""62-ds-a: own aperture photometry of DM Sge from TESScut FFI cutouts.

Saves ALL finite frames (with QUALITY) so masks can be applied in the analysis.
Aperture sums are background-subtracted (not normalised).
"""
from __future__ import annotations

import pathlib

import numpy as np
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
CUT = OUT / "cutouts"
SECTORS = [14, 40, 54, 80, 81]
R1, R2 = 1.5, 3.0
RIN, ROUT = 4.0, 5.2


def phot(sec):
    f = CUT / f"s{sec:04d}.fits"
    with fits.open(f) as h:
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"], int)
        img = np.asarray(d["FLUX"], float)
        cad = np.asarray(d["CADENCENO"], float)
    m = np.isfinite(t) & np.isfinite(img).all(axis=(1, 2))
    t, img, cad, q = t[m], img[m], cad[m], q[m]
    med = np.median(img, axis=0)
    box = med[4:7, 4:7]
    by, bx = np.unravel_index(np.argmax(box), box.shape)
    iy, ix = by + 4, bx + 4
    yy, xx = np.mgrid[0:11, 0:11]
    r = np.hypot(yy - iy, xx - ix)
    a1, a2 = r <= R1, r <= R2
    ann = (r >= RIN) & (r <= ROUT)
    bkg = np.median(img[:, ann], axis=1)
    f1 = img[:, a1].sum(axis=1) - bkg * a1.sum()
    f2 = img[:, a2].sum(axis=1) - bkg * a2.sum()
    print(f"s{sec}: n={len(t)} target=({ix},{iy}) med f1/f2={np.median(f1):.0f}/{np.median(f2):.0f}", flush=True)
    return dict(t=t, f1=f1, f2=f2, q=q, cad=cad, iy=iy, ix=ix, bkg=bkg)


if __name__ == "__main__":
    for sec in SECTORS:
        np.savez(OUT / f"phot_s{sec:04d}.npz", **phot(sec))
    print("saved photometry")
