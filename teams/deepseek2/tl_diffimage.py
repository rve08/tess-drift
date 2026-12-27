"""Where do the 1.684734 d dips of TIC 356318101 come from?  Difference-image
centroid in the TESScut pixels (own code)."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
ROOT = TEAM / "cache" / "three_leads"
CUT = ROOT / "tesscut" / "356318101"
P2 = 1.6847344600021512
P_IN = 3.25777
PH_DIP = 0.692

# inner eclipse times from the prior TESS-SPOC fit table
FIT = pd.read_csv(TEAM / "cache" / "changing_leads" / "tess_sector_fits.csv")
FIT = FIT[(FIT.tic == 356318101) & (FIT.prov == "TESS-SPOC")].set_index("sector")


def main():
    rows = []
    for f in sorted(CUT.glob("s*.fits")):
        sec = int(f.stem[1:])
        h = fits.open(f)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        flux = np.asarray(d["FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        w = WCS(h[2].header)
        info = __import__("json").loads((TEAM / "cache" / "changing_leads" / "info.json").read_text())
        x0, y0 = w.all_world2pix(info["356318101"]["TIC_ra"], info["356318101"]["TIC_dec"], 0)
        x0 = float(np.ravel(x0)[0]); y0 = float(np.ravel(y0)[0])
        h.close()
        good = np.isfinite(t) & (q == 0) & np.all(np.isfinite(flux), axis=(1, 2))
        t = t[good]; flux = flux[good]; q = q[good]

        ph = (t / P2) % 1.0
        dph = (ph - PH_DIP + 0.5) % 1.0 - 0.5

        Tp = float(FIT.loc[sec, "T_p"]); Ts = float(FIT.loc[sec, "T_s"])
        ep = ((t - Tp + P_IN / 2) % P_IN) - P_IN / 2
        es = ((t - Ts + P_IN / 2) % P_IN) - P_IN / 2
        inner = (np.abs(ep) < 0.05 * P_IN) | (np.abs(es) < 0.05 * P_IN)
        ind = (np.abs(dph) < 0.015) & (~inner)  # ~2 h dip window, not inner eclipse
        out = (~ind) & (~inner) & (np.abs(dph) > 0.06)

        diff = np.nanmean(flux[ind], axis=0) - np.nanmean(flux[out], axis=0)
        yy, xx = np.indices(diff.shape)
        rr = np.hypot(xx - x0, yy - y0)

        # aperture sum depth (same cutout, r=1.5 pix)
        dd = rr <= 1.5
        ap = np.nansum(flux[:, dd], axis=1)
        base = np.median(ap[out])
        depth = (np.median(ap[out]) - np.median(ap[ind])) / base

        # centroid inside a radius of 3.5 px, positive deficit weights
        mm = rr <= 3.5
        sigma_bkg = 1.4826 * np.median(np.abs(diff[mm] - np.median(diff[mm])))
        wt = np.where(mm, np.maximum(-diff - 2 * sigma_bkg, 0.0), 0.0)
        if wt.sum() > 0:
            cx = (wt * xx).sum() / wt.sum()
            cy = (wt * yy).sum() / wt.sum()
            off = np.hypot(cx - x0, cy - y0) * 21.0
        else:
            cx = cy = np.nan; off = np.nan

        # centroid of the target star in the median image (control / astrometry)
        img = np.nanmedian(flux[out], axis=0)
        wimg = np.maximum(img - np.median(img[rr > 3.5]), 0) * (rr <= 3.5)
        sx = (wimg * xx).sum() / wimg.sum(); sy = (wimg * yy).sum() / wimg.sum()

        # bootstrap the diff-image centroid (resampling the cadences)
        boot = []
        rng = np.random.default_rng(1234 + sec)
        n1, n2 = ind.sum(), out.sum()
        for _ in range(200):
            i1 = rng.integers(0, n1, n1); i2 = rng.integers(0, n2, n2)
            df = flux[ind][i1].mean(0) - flux[out][i2].mean(0)
            ww = np.where(mm, np.maximum(-df - 2 * sigma_bkg, 0.0), 0.0)
            if ww.sum() > 0:
                boot.append(np.hypot((ww * xx).sum() / ww.sum() - x0,
                                     (ww * yy).sum() / ww.sum() - y0) * 21.0)
        bo = np.array(boot)
        # control: inner-eclipse difference image (primary, local window)
        dph_in = ((t - Tp + P_IN / 2) % P_IN) - P_IN / 2
        ind_in = np.abs(dph_in) < 0.02 * P_IN
        out_in = (~ind_in) & (np.abs(dph_in) > 0.08 * P_IN) & (~ind) & (np.abs(dph) > 0.06)
        diff_in = np.nanmean(flux[ind_in], axis=0) - np.nanmean(flux[out_in], axis=0)
        si = 1.4826 * np.median(np.abs(diff_in[mm] - np.median(diff_in[mm])))
        wi = np.where(mm, np.maximum(-diff_in - 2 * si, 0.0), 0.0)
        cxi = (wi * xx).sum() / wi.sum(); cyi = (wi * yy).sum() / wi.sum()
        off_in = np.hypot(cxi - x0, cyi - y0) * 21.0

        rows.append(dict(sector=sec, n_in=int(ind.sum()), n_out=int(out.sum()),
                         depth=float(depth), cx=cx, cy=cy, offset_arcsec=float(off),
                         boot_med=float(np.median(bo)), boot_p16=float(np.percentile(bo, 16)),
                         boot_p84=float(np.percentile(bo, 84)),
                         x0=x0, y0=y0, target_img_x=sx, target_img_y=sy,
                         primary_offset_arcsec=float(off_in),
                         cx_primary=cxi, cy_primary=cyi,
                         sigma_px=float(sigma_bkg)))
        print(f"s{sec} n_in {ind.sum()} depth {depth*100:.2f}%  target ({x0:.2f},{y0:.2f}) "
              f"centroid ({cx:.2f},{cy:.2f}) offset {off:.2f}'' boot {np.median(bo):.2f} "
              f"({np.percentile(bo,16):.2f}-{np.percentile(bo,84):.2f}) | primary eclipse centroid "
              f"offset {off_in:.2f}''", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "tl_diffimage_356318101.csv", index=False)
    print(out.to_string())


if __name__ == "__main__":
    main()
