"""57-ds3-a: own aperture photometry of the own TESScut cutouts (r=1.5, r=2.5 px)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
CUT = D / "tesscut"
OUT = D / "phot"
OUT.mkdir(parents=True, exist_ok=True)
TIC_RA, TIC_DEC = 114.797556102384, -1.87146847967556


def masks(x, y, rmax):
    yy, xx = np.mgrid[0:11, 0:11]
    rr = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    return rr


def main():
    info = []
    for sec in [7, 34, 88, 111]:
        f = CUT / f"s{sec:04d}.fits"
        h = fits.open(f)
        d = h[1].data
        w = WCS(h[2].header)
        x, y = w.all_world2pix([[TIC_RA, TIC_DEC]], 0)[0]
        rr = masks(x, y, 0)
        ann = (rr >= 4.5) & (rr <= 6.5)
        t = np.asarray(d["TIME"], float)
        fl = np.asarray(d["FLUX"], float)  # (n, 11, 11)
        q = np.asarray(d["QUALITY"]).astype(np.int64)
        # FIX (recorded in report): S111 goes over the CCD edge: columns 7-10 are
        # 0 in the quality==0 data (and -142 in the flagged rows).  A pixel is
        # called valid if its median over the quality==0 rows is > 30 e/s.
        q0 = q == 0
        pix_valid = np.median(fl[q0], axis=0) > 30
        ann_v = ann & pix_valid
        bkg = np.nanmedian(fl[:, ann_v], axis=1)
        info.append(dict(sector=sec, x=float(x), y=float(y), n=len(t),
                         ann_all=int(ann.sum()), ann_n=int(ann_v.sum()),
                         pix_valid=int(pix_valid.sum()), q0=int(q0.sum()),
                         qvals_top=pd.Series(q).value_counts().head(8).to_dict(),
                         bkg_med=float(np.nanmedian(bkg)),
                         tmin=float(np.nanmin(t)), tmax=float(np.nanmax(t))))
        for rad in (1.5, 2.5):
            ap_geo = rr <= rad
            ap = ap_geo & pix_valid
            raw = np.nansum(fl[:, ap], axis=1)
            fpsf = raw - bkg * int(ap.sum())
            np.savez(OUT / f"cut_s{sec:04d}_r{rad:.1f}.npz",
                     t=t, flux=fpsf, raw=raw, bkg=bkg, quality=q, x=x, y=y,
                     n_ap=int(ap.sum()), n_ap_geo=int(ap_geo.sum()), pix_valid=pix_valid)
            print(f"s{sec} r={rad} nap={int(ap.sum())}/{int(ap_geo.sum())} validpix={int(pix_valid.sum())} "
                  f"n={len(t)} good={np.isfinite(t).sum()} "
                  f"med raw={np.nanmedian(raw):.1f} med fpsf={np.nanmedian(fpsf):.1f} "
                  f"qc0frac={np.mean(q==0):.3f} bkg_med={np.nanmedian(bkg):.2f}", flush=True)
    pd.DataFrame(info).to_csv(OUT / "cutout_info.csv", index=False)
    for row in info:
        print(row, flush=True)


if __name__ == "__main__":
    main()
