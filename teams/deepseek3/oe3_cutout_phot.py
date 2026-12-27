"""63-ds3-a: own two-aperture photometry of the 15x15 cutouts and dip measurements."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses" / "seven_dips"
CUT = D / "cut"
PHOT = D / "phot"
PHOT.mkdir(exist_ok=True)
COORD = {
    "441738417": (259.09050, 74.10991, [2785.96, 3649.31]),
    "170185718": (298.06383, 37.00159, [3508.62]),
    "387107961": (283.90921, -62.48080, [4201.55, 4202.39]),
    "176615103": (87.54028, -0.61168, [1475.43]),
    "187261476": (72.66405, 40.85792, [2917.72]),
    "430002604": (323.64904, 58.86047, [2843.36]),
    "431878376": (120.20292, -19.55985, [3691.96]),
}
W = 0.05  # fixed dip window in days from the rule


def load_cut(tic, sec):
    h = fits.open(CUT / f"{tic}_s{sec:04d}.fits")
    d = h[1].data
    ra, dec, _ = COORD[tic]
    w = WCS(h[2].header)
    x, y = w.all_world2pix([[ra, dec]], 0)[0]
    return h, d, x, y


def phot_one(tic, sec):
    h, d, x, y = load_cut(tic, sec)
    t = np.asarray(d["TIME"], float)
    fl = np.asarray(d["FLUX"], float)
    q = np.asarray(d["QUALITY"]).astype(np.int64)
    q0 = (q == 0) & np.isfinite(t)
    pix_valid = np.median(fl[q0], axis=0) > 10.0
    yy, xx = np.mgrid[0:15, 0:15]
    rr = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    ann_geo = (rr >= 5.0) & (rr <= 7.0)
    ann = ann_geo & pix_valid
    bkg = np.nanmedian(fl[:, ann], axis=1)
    out = dict(sector=sec, x=float(x), y=float(y), n_total=len(t),
               n_q0=int(q0.sum()), pix_valid=int(pix_valid.sum()),
               ann_n=int(ann.sum()), tmin=float(np.nanmin(t)), tmax=float(np.nanmax(t)),
               bkg_med=float(np.nanmedian(bkg)))
    for rad in (1.5, 2.5):
        ap = (rr <= rad) & pix_valid
        raw = np.nansum(fl[:, ap], axis=1)
        fpsf = raw - bkg * int(ap.sum())
        np.savez(PHOT / f"{tic}_s{sec:04d}_r{rad:.1f}.npz", t=t, flux=fpsf, bkg=bkg,
                 quality=q, x=x, y=y, n_ap=int(ap.sum()), pix_valid=pix_valid)
        out[f"n_ap_{rad}"] = int(ap.sum())
        out[f"flux_med_{rad}"] = float(np.nanmedian(fpsf[q0]))
        out[f"qc0_frac"] = float(q0.mean())
    # save all-quality info list
    return out


def dip_measure(tic, sec, t_dip):
    rows = []
    for rad in (1.5, 2.5):
        z = np.load(PHOT / f"{tic}_s{sec:04d}_r{rad:.1f}.npz")
        t = z["t"]; fl = z["flux"]; q = z["quality"].astype(np.int64)
        good = (q == 0) & np.isfinite(t) & np.isfinite(fl)
        t = t[good]; fl = fl[good]; q = q[good]
        ind = np.abs(t - t_dip) < W
        base = (np.abs(t - t_dip) > 0.5) & (np.abs(t - t_dip) < 1.5)
        med = np.nanmedian(fl[base]) if base.any() else np.nan
        depth = 1 - np.mean(fl[ind]) / med if ind.any() else np.nan
        # error from baseline scatter + in-window scatter
        sb = np.std(fl[base], ddof=1) / np.sqrt(base.sum()) if base.sum() > 1 else np.nan
        si = np.std(fl[ind], ddof=1) / np.sqrt(ind.sum()) if ind.sum() > 1 else np.nan
        err = np.sqrt(sb ** 2 + si ** 2) / med if np.isfinite(sb) and np.isfinite(si) else np.nan
        # baseline on both sides
        bx = np.abs(t - t_dip)
        left = (t < t_dip - 0.5) & (t > t_dip - 1.5)
        right = (t > t_dip + 0.5) & (t < t_dip + 1.5)
        rows.append(dict(tic=tic, sector=sec, t_dip=t_dip, aperture_rad=rad,
                         n_in=int(ind.sum()), n_base=int(base.sum()),
                         n_left=int(left.sum()), n_right=int(right.sum()),
                         depth=depth, depth_err=err, z=depth / err if err and err > 0 else np.nan,
                         base_med=med, tmin=t.min(), tmax=t.max(),
                         t_start_gap=float(t_dip - t.min()), t_end_gap=float(t.max() - t_dip),
                         q_nonzero=int((q != 0).sum()),
                         q_in_nonzero=int((q[np.abs(z["t"][good] - t_dip) < W] != 0).sum())))
    # difference image and centroid
    h, d, x, y = load_cut(tic, sec)
    t = np.asarray(d["TIME"], float)
    fl = np.asarray(d["FLUX"], float)
    q = np.asarray(d["QUALITY"]).astype(np.int64)
    good = (q == 0) & np.isfinite(t)
    inw = good & (np.abs(t - t_dip) < W)
    basem = good & (np.abs(t - t_dip) > 0.5) & (np.abs(t - t_dip) < 1.5)
    yy, xx = np.mgrid[0:15, 0:15]
    rr = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    if inw.sum() > 0 and basem.sum() > 0:
        di = np.mean(fl[inw], axis=0) - np.median(fl[basem], axis=0)
        m = (rr <= 2.5) & (di < 0)
        wgt = np.where(m, -di, 0.0)
        if wgt.sum() > 0:
            cx = float((wgt * xx).sum() / wgt.sum())
            cy = float((wgt * yy).sum() / wgt.sum())
        else:
            cx = cy = np.nan
        peak = np.unravel_index(int(np.argmin(np.where(rr <= 3.0, di, 1e9))), di.shape)
        dirow = dict(tic=tic, sector=sec, t_dip=t_dip, n_in_img=int(inw.sum()),
                     n_base_img=int(basem.sum()), x_target=float(x), y_target=float(y),
                     cx=cx, cy=cy, centroid_offset_px=float(np.hypot(cx - x, cy - y)) if np.isfinite(cx) else np.nan,
                     peak_x=int(peak[1]), peak_y=int(peak[0]),
                     peak_sep_px=float(np.hypot(peak[1] - x, peak[0] - y)),
                     peak_deficit=float(-di[peak]), deficit_sum_2p5=float(wgt.sum()))
    else:
        dirow = dict(tic=tic, sector=sec, t_dip=t_dip, n_in_img=int(inw.sum()), n_base_img=int(basem.sum()))
    return rows, dirow


if __name__ == "__main__":
    info = []
    dirows = []
    for f in sorted(CUT.glob("*.fits")):
        tic = f.stem.split("_")[0]
        sec = int(f.stem.split("_s")[1])
        z = phot_one(tic, sec)
        info.append(z)
        print("PHOT", tic, sec, {k: z[k] for k in ["x", "y", "n_total", "n_q0", "pix_valid", "ann_n",
                                                     "tmin", "tmax", "flux_med_1.5", "flux_med_2.5"]}, flush=True)
        for td in COORD[tic][2]:
            if z["tmin"] - 0.1 <= td <= z["tmax"] + 0.1:
                rows, dirow = dip_measure(tic, sec, td)
                dirows.append(dirow)
                for r in rows:
                    print("  DIP", {k: r[k] for k in ["tic", "t_dip", "aperture_rad", "n_in", "depth", "depth_err", "z", "t_start_gap", "t_end_gap"]}, flush=True)
                print("  DIFF", dirow, flush=True)
    pd.DataFrame(info).to_csv(D / "phot_info.csv", index=False)
    # write dip/diff rows
    allrows = []
    for f in sorted(CUT.glob("*.fits")):
        tic = f.stem.split("_")[0]; sec = int(f.stem.split("_s")[1])
        for td in COORD[tic][2]:
            h, d, x, y = load_cut(tic, sec)
            t = np.asarray(d["TIME"], float)
            if np.nanmin(t) - 0.1 <= td <= np.nanmax(t) + 0.1:
                rr, _ = dip_measure(tic, sec, td)
                allrows += rr
    pd.DataFrame(allrows).to_csv(D / "dip_photometry.csv", index=False)
    pd.DataFrame(dirows).to_csv(D / "dip_diffimage.csv", index=False)
    print("saved", len(allrows), "dip rows,", len(dirows), "diff rows")
