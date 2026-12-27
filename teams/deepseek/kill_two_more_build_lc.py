"""Build two-aperture light curves from the TESSCut FFI cutouts for 60-ds-a.

Aperture radii (pixels) are fixed from the radial profile before looking at
residuals: A = 2.0 px (about 1/3 of the light), B = 3.5 px (~2/3); a 5-7.5 px
annulus gives the local background.  QUALITY == 0 is used.
"""
from __future__ import annotations
import pathlib
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
CUT = TEAM / "cache" / "kill_two_more" / "cutouts"
OUT = TEAM / "cache" / "kill_two_more" / "lc"
OUT.mkdir(parents=True, exist_ok=True)
RADII = [0.8, 1.0, 1.3, 1.5, 2.0, 2.5, 3.5]
BIN, BOUT = 5.0, 7.5
TARGETS = {
    396654438: (214.684423, -77.531612),
    170740143: (298.409827, 40.156761),
}


def make_wcs(hd):
    w = WCS(naxis=2)
    w.wcs.crpix = [hd["1CRPX5"], hd["2CRPX5"]]
    w.wcs.crval = [hd["1CRVL5"], hd["2CRVL5"]]
    w.wcs.pc = [[hd["11PC5"], hd["12PC5"]], [hd["21PC5"], hd["22PC5"]]]
    w.wcs.ctype = [hd["1CTYP5"], hd["2CTYP5"]]
    return w


def main():
    rows = []
    for tic, (ra, dec) in TARGETS.items():
        for p in sorted((CUT / str(tic)).glob("sector_*.fits")):
            sec = int(p.stem.split("_")[1])
            with fits.open(p, memmap=True) as h:
                hd = h[1].header
                d = h[1].data
                t = np.array(d["TIME"], float)
                q = np.array(d["QUALITY"], int)
                F = np.asarray(d["FLUX"], float)
                E = np.asarray(d["FLUX_ERR"], float)
                pos1 = np.array(d["POS_CORR1"], float)
                pos2 = np.array(d["POS_CORR2"], float)
                # possible missing frames have NaN flux
            w = make_wcs(hd)
            px, py = w.all_world2pix(ra, dec, 0)
            ny, nx = F.shape[1], F.shape[2]
            yy, xx = np.indices((ny, nx))
            rr = np.hypot(xx + 1.0 - (px + 1.0), yy + 1.0 - (py + 1.0))
            ann = (rr >= BIN) & (rr <= BOUT)
            good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
            nann = max(ann.sum(), 1)
            bg = np.median(F[:, ann], axis=1)
            rec = dict(tic=tic, sector=sec, t=t, quality=q, good=good,
                       bg=bg, pos1=pos1, pos2=pos2)
            for R in RADII:
                m = rr <= R
                rec[f"f{int(round(R*10)):02d}"] = np.sum(F[:, m], axis=1) - m.sum() * bg
                rec[f"e{int(round(R*10)):02d}"] = np.sqrt(
                    np.sum(E[:, m] ** 2, axis=1) + m.sum() ** 2 * np.median(E[:, ann]) ** 2)
            # keep legacy names for the first build
            rec["f1"] = rec["f20"]; rec["f2"] = rec["f35"]
            rec["e1"] = rec["e20"]; rec["e2"] = rec["e35"]
            rows.append(pd.DataFrame(rec))
            print(tic, sec, "n", len(t), "good", int(good.sum()),
                  "med f15", round(float(np.median(rec["f15"][good])), 1),
                  "med f35", round(float(np.median(rec["f35"][good])), 1), flush=True)
    allr = pd.concat(rows, ignore_index=True)
    allr.to_csv(OUT / "aperture_lc.csv", index=False)
    allr.to_csv(OUT / "aperture_lc_multiradius.csv", index=False)
    print("WROTE", OUT / "aperture_lc_multiradius.csv", allr.shape)


if __name__ == "__main__":
    main()
