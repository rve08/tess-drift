"""Independent TARS reduction check for TIC 19492883 (five full sectors).

Same super-Gaussian model and seeds as the TESScut cutout fits.  TARS is a
different FFI reduction from QLP, so it tests whether the QLP depth trend
(primary .264 -> .329) is present in an independent light curve.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import kt_tess_model  # noqa: E402
from kt_tess_model import fit_sector  # noqa: E402

ROOT = TEAM / "cache" / "three_leads"
TESS = TEAM / "cache" / "changing_leads" / "tess" / "19492883"
P = 16.00461
HS = (1.4 / 24, 1.0 / 24)
PS = (2.5, 2.7)


def main():
    seed = pd.read_csv(ROOT / "tl_cutout_fits.csv")
    seed = seed[(seed.tic == 19492883) & (seed.radius == 1.5)].set_index("sector")
    rows = []
    for sec in (8, 9, 35, 62, 89):
        f = next(TESS.glob(f"*tars*s{sec:04d}*.fits"))
        d = fits.open(f)[1].data
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d["FLUX"], float)
        m = np.isfinite(t) & np.isfinite(y)
        t, y = t[m], y[m]
        y = y / np.nanmedian(y)
        texp = float(np.median(np.diff(t)))
        rec = dict(t=t, y=y, texp=texp, sector=sec)
        tp, ts = float(seed.loc[sec, "T_p"]), float(seed.loc[sec, "T_s"])
        kt_tess_model.initial_centres = (
            lambda tt, yy, P0, sd=(tp, ts): (sd[0], sd[1], 0.30, 0.07))
        out, _ = fit_sector(rec, P, p_init=PS, fix_p=False, h_init=HS, fix_P=True)
        rows.append(dict(tic=19492883, prov="TARS", sector=sec, **out))
        print(f"s{sec} ok{out['success']} sig{out['resid_sigma']:.4f} "
              f"dp{out['d_p']:.4f}+-{out['e_d_p']:.4f} FWHMp{out['fwhm_p_h']:.2f} "
              f"ds{out['d_s']:.4f}+-{out['e_d_s']:.4f} FWHMs{out['fwhm_s_h']:.2f}", flush=True)
        pd.DataFrame(rows).to_csv(ROOT / "tl_tars_19492883.csv", index=False)


if __name__ == "__main__":
    main()
