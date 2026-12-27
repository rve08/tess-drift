"""Difference-image centroids for TIC 19492883 (five TESScut sectors).

There is an equal-brightness Gaia neighbour 65 arcsec (3.1 px) away, so the
question 'stray light in the TESS pixels?' needs the light centre of the
deep eclipse in the pixels, not just aperture photometry.  Computed for the
primary (deep) eclipse; the inner secondary is also done as a control.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "three_leads"
CUT = ROOT / "tesscut" / "19492883"
INFO = json.loads((TEAM / "cache" / "changing_leads" / "info.json").read_text())
P = 16.00461
FITS = pd.read_csv(ROOT / "tl_cutout_fits.csv")
FITS = FITS[(FITS.tic == 19492883) & (FITS.radius == 1.5)].set_index("sector")
NB = pd.read_csv(ROOT / "gaia" / "neighbours_19492883.csv")
NB = NB[NB.source_id != 5631083041417681920]


def deff(diff, mm, xx, yy, x0, y0):
    sig = 1.4826 * np.median(np.abs(diff[mm] - np.median(diff[mm])))
    w = np.where(mm, np.maximum(-diff - 2 * sig, 0.0), 0.0)
    if w.sum() <= 0:
        return np.nan, np.nan, sig
    return (w * xx).sum() / w.sum(), (w * yy).sum() / w.sum(), sig


def main():
    rows = []
    for sec in (8, 9, 35, 62, 89):
        h = fits.open(CUT / f"s{sec:04d}.fits")
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        flux = np.asarray(d["FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        w = WCS(h[2].header)
        ra0, dec0 = INFO["19492883"]["TIC_ra"], INFO["19492883"]["TIC_dec"]
        x0, y0 = [float(np.ravel(v)[0]) for v in w.all_world2pix(ra0, dec0, 0)]
        # bright Gaia neighbour positions in pixels (the equal-brightness one
        # is 3.1 px = 65 arcsec away; a G~19.6 star lies 0.7 px away but is
        # negligible in flux, so only keep G < 16)
        npos = []
        for _, r in NB.iterrows():
            xn, yn = [float(np.ravel(v)[0]) for v in w.all_world2pix(r.ra, r.dec, 0)]
            rr = np.hypot(xn - x0, yn - y0)
            if rr < 5 and r.phot_g_mean_mag < 16:
                npos.append((r.source_id, r.phot_g_mean_mag, xn, yn, rr))
        npos.sort(key=lambda z: z[4])
        h.close()
        ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(flux), axis=(1, 2))
        t, flux = t[ok], flux[ok]
        tp, ts = float(FITS.loc[sec, "T_p"]), float(FITS.loc[sec, "T_s"])
        dp = ((t - tp + P / 2) % P) - P / 2
        ds = ((t - ts + P / 2) % P) - P / 2
        yy, xx = np.indices(flux.shape[1:])
        rr = np.hypot(xx - x0, yy - y0)
        mm = rr <= 4.5
        rec = dict(sector=sec, target_x=x0, target_y=y0,
                   nbr_id=npos[0][0] if npos else -1,
                   nbr_G=npos[0][1] if npos else np.nan,
                   nbr_dist_arcsec=npos[0][4] * 21.0 if npos else np.nan,
                   nbr_x=npos[0][2] if npos else np.nan,
                   nbr_y=npos[0][3] if npos else np.nan)
        for tag, dph, other in (("primary", dp, ds), ("secondary", ds, dp)):
            inn = (np.abs(dph) < 0.035) & (np.abs(other) > 0.15)
            out = (np.abs(dph) > 0.15) & (np.abs(other) > 0.15)
            diff = np.nanmean(flux[inn], axis=0) - np.nanmean(flux[out], axis=0)
            cx, cy, sig = deff(diff, mm, xx, yy, x0, y0)
            # core centroid of the target star in the median out-of-eclipse
            # image (r<=1.5 px only, so the bright neighbour is excluded)
            img = np.nanmedian(flux[out], axis=0)
            core = rr <= 1.5
            wimg = np.maximum(img - np.median(img[rr > 4.5]), 0) * core
            sx = (wimg * xx).sum() / wimg.sum()
            sy = (wimg * yy).sum() / wimg.sum()
            rng = np.random.default_rng(777 + sec)
            boot = []
            n1, n2 = int(inn.sum()), int(out.sum())
            for _ in range(200):
                i1 = rng.integers(0, n1, n1)
                i2 = rng.integers(0, n2, n2)
                df = flux[inn][i1].mean(0) - flux[out][i2].mean(0)
                wx, wy, _ = deff(df, mm, xx, yy, x0, y0)
                if np.isfinite(wx):
                    boot.append(np.hypot(wx - sx, wy - sy) * 21.0)
            bo = np.array(boot)
            rec.update({
                f"{tag}_n": n1,
                f"{tag}_offset_arcsec": float(np.hypot(cx - x0, cy - y0) * 21.0),
                f"{tag}_offset_core_arcsec": float(np.hypot(cx - sx, cy - sy) * 21.0),
                f"{tag}_cx": cx, f"{tag}_cy": cy,
                f"{tag}_boot_med": float(np.median(bo)) if len(bo) else np.nan,
                f"{tag}_boot_p16": float(np.percentile(bo, 16)) if len(bo) else np.nan,
                f"{tag}_boot_p84": float(np.percentile(bo, 84)) if len(bo) else np.nan,
                f"{tag}_nbr_offset_arcsec": float(np.hypot(cx - rec["nbr_x"], cy - rec["nbr_y"]) * 21.0)
                if npos else np.nan,
                f"{tag}_img_x": sx, f"{tag}_img_y": sy,
                f"{tag}_sigma_px": float(sig),
            })
            print(f"s{sec} {tag} n={n1} offset_wcs {rec[f'{tag}_offset_arcsec']:.2f}'' "
                  f"offset_core {rec[f'{tag}_offset_core_arcsec']:.2f}'' "
                  f"(boot {rec[f'{tag}_boot_med']:.2f} {rec[f'{tag}_boot_p16']:.2f}-"
                  f"{rec[f'{tag}_boot_p84']:.2f}) nbr_offset "
                  f"{rec[f'{tag}_nbr_offset_arcsec']:.2f}''", flush=True)
        rows.append(rec)
        pd.DataFrame(rows).to_csv(ROOT / "tl_diffimage_19492883.csv", index=False)
    out = pd.DataFrame(rows)
    print(out.to_string())


if __name__ == "__main__":
    main()
