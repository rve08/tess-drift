"""Fixed-shape refit of the 19492883 TESScut cutouts (p=(2.5, 3.0)).

The free-shape fits gave a varying secondary exponent p_s (3.4 -> 2.6), which
makes the FWHM definition change.  A fixed shape (the same convention as the
earlier QLP fixed3 fits) gives a clean width comparison across apertures.
Partial sector 99 is left out; the S9 secondary is not covered.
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
CUT = ROOT / "tesscut" / "19492883"
INFO = json.loads((TEAM / "cache" / "changing_leads" / "info.json").read_text())


def main():
    prior = pd.read_csv(ROOT / "tl_cutout_fits.csv")
    prior = prior[(prior.tic == 19492883) & (prior.radius == 1.5)].set_index("sector")
    rows = []
    for sec in (8, 9, 35, 62, 89):
        h = fits.open(CUT / f"s{sec:04d}.fits")
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        flux = np.asarray(d["FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        w = WCS(h[2].header)
        x0, y0 = w.all_world2pix(INFO["19492883"]["TIC_ra"], INFO["19492883"]["TIC_dec"], 0)
        x0 = float(np.ravel(x0)[0]); y0 = float(np.ravel(y0)[0])
        h.close()
        ok = np.isfinite(t) & (q == 0)
        t, flux = t[ok], flux[ok]
        yy, xx = np.indices(flux.shape[1:])
        for r in (1.5, 2.5, 4.0):
            m = np.hypot(xx - x0, yy - y0) <= r
            a = (np.hypot(xx - x0, yy - y0) >= 4.5) & (np.hypot(xx - x0, yy - y0) <= 6.5)
            b = np.nanmedian(flux[:, a], axis=1)
            y = np.nansum(flux[:, m], axis=1) - m.sum() * b
            base = np.nanmedian(y)
            keep = np.isfinite(y) & (y > 0.4 * base) & (y < 1.05 * base)
            rec = dict(t=t[keep], y=y[keep] / base, texp=float(np.median(np.diff(t))), sector=sec)
            tp, ts = float(prior.loc[sec, "T_p"]), float(prior.loc[sec, "T_s"])
            kt_tess_model.initial_centres = (
                lambda tt, yy, P0, sd=(tp, ts): (sd[0], sd[1], 0.30, 0.07))
            out, _ = fit_sector(rec, 16.00461, p_init=(2.5, 3.0), fix_p=True,
                                h_init=(1.4 / 24, 1.0 / 24), fix_P=True)
            rows.append(dict(tic=19492883, sector=sec, radius=r, **out))
            print(f"s{sec} r{r} ok{out['success']} sig{out['resid_sigma']:.4f} "
                  f"dp{out['d_p']:.4f}+-{out['e_d_p']:.4f} FWHMp{out['fwhm_p_h']:.2f} "
                  f"ds{out['d_s']:.4f}+-{out['e_d_s']:.4f} FWHMs{out['fwhm_s_h']:.2f}",
                  flush=True)
            pd.DataFrame(rows).to_csv(ROOT / "tl_cutout_19492883_fixedp.csv", index=False)


if __name__ == "__main__":
    main()
