"""Job 72-ds3-a: own two-aperture TESS photometry from 15x15 cutouts."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one"
CUT = D / "cut"
OUT = D / "own"
OUT.mkdir(exist_ok=True)
RA, DEC = 129.389052, -15.570351
RADII = (1.5, 2.5, 3.0)


def extract(sec: int):
    h = fits.open(CUT / f"tic100945834_s{sec:04d}.fits")
    d = h[1].data
    t = np.asarray(d["TIME"], float)
    q = np.asarray(d["QUALITY"]).astype(np.int64)
    flux = np.asarray(d["FLUX"], float)
    bkg_arr = np.asarray(d["FLUX_BKG"], float) if "FLUX_BKG" in d.names else np.zeros_like(flux)
    err = np.asarray(d["FLUX_ERR"], float)
    w = WCS(h[2].header)
    x, y = w.all_world2pix([[RA, DEC]], 0)[0]
    yy, xx = np.mgrid[0:15, 0:15]
    rr = np.hypot(xx - x, yy - y)
    good = (q == 0) & np.isfinite(t)
    # The cutout FLUX_BKG column is identically zero for these FFIs.  Estimate
    # the sky level per cadence from a large, source-poor annulus instead.
    ann = (rr >= 4.5) & (rr <= 6.5)
    bkg_ann = np.nanmedian(flux[:, ann], axis=1)
    arrs = dict(t=t, q=q, x=np.float64(x), y=np.float64(y))
    for rad in RADII:
        ap = rr <= rad
        raw = np.nansum(flux[:, ap], axis=1)
        b = bkg_ann * int(ap.sum())
        b_file = np.nansum(bkg_arr[:, ap], axis=1)
        es = np.sqrt(np.nansum(err[:, ap] ** 2, axis=1))
        arrs[f"raw_r{rad}"] = raw
        arrs[f"bkg_r{rad}"] = b
        arrs[f"flux_r{rad}"] = raw - b
        arrs[f"bkg_file_r{rad}"] = b_file
        arrs[f"bkg_ann_r{rad}"] = bkg_ann
        arrs[f"err_r{rad}"] = es
    # also the cutout pixel-level median image for diagnostics / differences
    norm = np.where(good[:, None, None], flux, np.nan)
    arrs["med_image"] = np.nanmedian(norm, axis=0)
    # phase-binned flux by quality for inspection
    np.savez(OUT / f"own_s{sec:04d}.npz", **arrs)
    return t, q, arrs, x, y, rr


if __name__ == "__main__":
    for sec in [8, 34, 61, 88, 99]:
        t, q, a, x, y, rr = extract(sec)
        good = (q == 0) & np.isfinite(t)
        print(f"s{sec}: n={len(t)} q0={good.sum()} t={np.nanmin(t):.3f}-{np.nanmax(t):.3f} "
              f"x={x:.3f} y={y:.3f} n_small={int((rr<=1.5).sum())} n_large={int((rr<=2.5).sum())}")
        for rad in RADII:
            yf = a[f"flux_r{rad}"][good]
            print(f"  r{rad}: median={np.nanmedian(yf):.1f} std/med={np.nanstd(yf)/np.nanmedian(yf):.5f} "
                  f"raw-bkg med={np.nanmedian(a[f'bkg_r{rad}'][good]):.1f}")
