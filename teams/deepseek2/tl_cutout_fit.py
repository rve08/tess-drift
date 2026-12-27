"""Own aperture photometry from TESScut pixel cutouts (three lead stars).

Three circular apertures around the TIC position (r = 1.5, 2.5, 4.0 px) with
per-pixel background subtracted; fits the super-Gaussian eclipse model at the
corrected periods.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import kt_tess_model  # noqa: E402

from kt_tess_model import fit_sector  # noqa: E402

ROOT = TEAM / "cache" / "three_leads"
CUT = ROOT / "tesscut"
INFO = json.loads((TEAM / "cache" / "changing_leads" / "info.json").read_text())

PERIOD = {"66033395": 3.1632137, "19492883": 16.00461, "356318101": 3.25777}
HS = {"66033395": (1.5 / 24, 1.2 / 24), "19492883": (1.4 / 24, 1.0 / 24),
      "356318101": (2.15 / 24, 2.3 / 24)}
PS = {"66033395": (2.5, 2.5), "19492883": (2.5, 2.7), "356318101": (3.3, 3.4)}


def cut_arrays(tic, sec):
    h = fits.open(CUT / tic / f"s{sec:04d}.fits")
    d = h[1].data
    t = np.asarray(d["TIME"], float)
    flux = np.asarray(d["FLUX"], float)
    bkg = np.asarray(d["FLUX_BKG"], float)
    q = np.asarray(d["QUALITY"], int)
    w = WCS(h[2].header)
    ra = INFO[tic]["TIC_ra"]
    dec = INFO[tic]["TIC_dec"]
    x0, y0 = w.all_world2pix(ra, dec, 0)
    x0 = float(np.ravel(x0)[0]); y0 = float(np.ravel(y0)[0])
    h.close()
    ok = np.isfinite(t) & (q == 0)
    return t[ok], flux[ok], bkg[ok], x0, y0


def aperture(t, flux, bkg, x0, y0, r, ann=(4.5, 6.5)):
    yy, xx = np.indices(flux.shape[1:])
    d = np.hypot(xx - x0, yy - y0)
    m = d <= r
    a = (d >= ann[0]) & (d <= ann[1])
    # The cutout FLUX_BKG column is zero for these FFI cutouts; use the outer
    # annulus of the image itself as the background (per cadence median).
    b = np.nanmedian(flux[:, a], axis=1)
    y = np.nansum(flux[:, m], axis=1) - m.sum() * b
    return y, b, m.sum()


def main():
    rows = []
    orig_initial = kt_tess_model.initial_centres
    # For 19492883 seed the eclipse centres with the previous QLP fit; the
    # default blind phase-bin initialiser locked onto the wrong dip in some
    # cutout apertures.
    seed = {}
    prior = pd.read_csv(TEAM / "cache" / "changing_leads" / "tess_19492883_trueP_fits.csv")
    prior = prior[prior["mode"] == "fixed3"].set_index("sector")
    for sec in prior.index:
        seed[("19492883", int(sec))] = (float(prior.loc[sec, "T_p"]), float(prior.loc[sec, "T_s"]))
    for tic in PERIOD:
        secs = sorted(int(f.stem[1:]) for f in (CUT / tic).glob("s*.fits"))
        print("=====", tic, secs, flush=True)
        # median image for a neighbour look
        for sec in secs:
            h = fits.open(CUT / tic / f"s{sec:04d}.fits")
            img = np.nanmedian(np.asarray(h[1].data["FLUX"], float), axis=0)
            w = WCS(h[2].header)
            x0, y0 = w.all_world2pix(INFO[tic]["TIC_ra"], INFO[tic]["TIC_dec"], 0)
            x0 = float(np.ravel(x0)[0]); y0 = float(np.ravel(y0)[0])
            # brightest 3 pixels not target
            yy, xx = np.indices(img.shape)
            other = np.hypot(xx - x0, yy - y0) > 2.0
            k = np.argsort(np.nan_to_num(img))[-1]
            mx = np.unravel_index(np.argmax(np.where(other, img, np.nan)), img.shape)
            ticval = img[int(round(y0)), int(round(x0))]
            print(f"  s{sec} med peak={np.nanmax(img):.1f} target={ticval:.1f} othermax={img[mx]:.1f} at {mx} dist={np.hypot(mx[1]-x0,mx[0]-y0):.1f}", flush=True)
            h.close()

        for sec in secs:
            t, flux, bkg, x0, y0 = cut_arrays(tic, sec)
            texp = float(np.median(np.diff(t)))
            for r in (1.5, 2.5, 4.0):
                y, b, npix = aperture(t, flux, bkg, x0, y0, r)
                base = np.nanmedian(y)
                # drop the scattered-light ramp at the start of the sector and
                # any positive outliers (keep eclipse bottoms down to 0.4*base)
                m = np.isfinite(y) & np.isfinite(t) & (y > 0.4 * base) & (y < 1.05 * base)
                tt = t[m]
                yy = y[m] / base
                rec = dict(t=tt, y=yy, texp=texp, sector=sec)
                sd = seed.get((tic, sec))
                if sd is not None:
                    kt_tess_model.initial_centres = (
                        lambda t, y, P0, sd=sd: (sd[0], sd[1], 0.30, 0.07))
                else:
                    kt_tess_model.initial_centres = orig_initial
                try:
                    out, _ = fit_sector(rec, PERIOD[tic], p_init=PS[tic], fix_p=False,
                                        h_init=HS[tic], fix_P=True)
                    row = dict(tic=tic, sector=sec, radius=r, npix=int(npix),
                               bkg_med=float(np.nanmedian(b[m])), **out)
                    rows.append(row)
                    print("  s%d r%.1f n%d ok%s sig%.4f dp%.4f+-%.4f FWHMp%.2f p%.2f ds%.4f+-%.4f FWHMs%.2f p%.2f"
                          % (sec, r, out["n"], out["success"], out["resid_sigma"],
                             out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["p_p"],
                             out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["p_s"]), flush=True)
                except Exception as exc:  # noqa: BLE001
                    print("  ERR", sec, r, repr(exc)[:200], flush=True)
            pd.DataFrame(rows).to_csv(ROOT / "tl_cutout_fits.csv", index=False)


if __name__ == "__main__":
    main()
