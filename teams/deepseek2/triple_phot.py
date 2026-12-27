"""58-ds2-a: own aperture photometry from TESScut cutouts (two apertures)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from astropy.io import fits

import triple_lib as tl

CUT = tl.OUT / "cutouts"
SECTORS = {
    "421256472": [12, 13, 38, 39, 65, 66, 93, 101],
    "270848701": [8, 9, 35, 36, 62, 63],
    "353151196": [14, 40, 54, 80, 81],
}
R1, R2 = 1.5, 3.0     # small and large aperture radii (pixels)
RIN, ROUT = 4.0, 5.2  # background annulus


def phot(tic, sec):
    f = CUT / tic / f"s{sec:04d}.fits"
    with fits.open(f) as h:
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"], int)
        img = np.asarray(d["FLUX"], float)  # (n, 11, 11)
        cad = np.asarray(d["CADENCENO"], float)
    m = np.isfinite(t) & (q == 0) & np.isfinite(img).all(axis=(1, 2))
    t, img = t[m], img[m]
    med = np.median(img, axis=0)
    # target = brightest pixel in the 3x3 box around the cutout centre (5,5)
    box = med[4:7, 4:7]
    by, bx = np.unravel_index(np.argmax(box), box.shape)
    iy, ix = by + 4, bx + 4
    yy, xx = np.mgrid[0:11, 0:11]
    r = np.hypot(yy - iy, xx - ix)
    a1 = r <= R1
    a2 = r <= R2
    ann = (r >= RIN) & (r <= ROUT)
    bkg = np.median(img[:, ann], axis=1)
    f1 = img[:, a1].sum(axis=1) - bkg * a1.sum()
    f2 = img[:, a2].sum(axis=1) - bkg * a2.sum()
    return dict(tic=tic, sector=sec, t=t, f1=f1 / np.median(f1), f2=f2 / np.median(f2),
                img=img, iy=iy, ix=ix, med=med, cad=cad)


def template_sub(t, y, T0, P, nb=400):
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        mm = bi == i
        if mm.sum() >= 2:
            prof[i] = np.median(y[mm])
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    prof = np.convolve(np.r_[prof[-1], prof, prof[0]], [0.25, 0.5, 0.25], mode="valid")
    return y / prof[bi] - 1.0


EPH = {"421256472": (1630.90650, 2.32455533),
       "270848701": (1551.81068, 0.45415990),
       "353151196": (1683.87546, 2.77532231)}

if __name__ == "__main__":
    rows = []
    for tic, secs in SECTORS.items():
        T0, P = EPH[tic]
        for sec in secs:
            r = phot(tic, sec)
            res1 = template_sub(r["t"], r["f1"], T0, P)
            res2 = template_sub(r["t"], r["f2"], T0, P)
            sig1 = 1.4826 * np.median(np.abs(res1 - np.median(res1)))
            sig2 = 1.4826 * np.median(np.abs(res2 - np.median(res2)))
            print(f"{tic} s{sec:3d} n={len(r['t']):5d} target=({r['ix']},{r['iy']}) "
                  f"sig1={sig1:.5f} min1={res1.min():.4f} sig2={sig2:.5f} min2={res2.min():.4f}")
            np.savez(tl.OUT / f"phot_{tic}_s{sec:04d}.npz", t=r["t"], f1=r["f1"], f2=r["f2"],
                     res1=res1, res2=res2, iy=r["iy"], ix=r["ix"])
            # dips below -4 sigma in either aperture
            for name, res, sig in [("small", res1, sig1), ("large", res2, sig2)]:
                mm = res < -4 * sig
                tt = r["t"][mm]
                if len(tt) == 0:
                    continue
                cuts = np.where(np.diff(tt) > 0.08)[0] + 1
                for g in np.split(np.arange(len(tt)), cuts):
                    if len(g) < 2:
                        continue
                    rows.append(dict(tic=tic, sector=sec, ap=name, t0=tt[g[0]], t1=tt[g[-1]],
                                     dur=tt[g[-1]] - tt[g[0]], min_res=res[mm][g].min(), n=len(g)))
    pd.DataFrame(rows).to_csv(tl.OUT / "phot_dip_clusters.csv", index=False)
    print("clusters", len(rows))
