"""58-ds2-a: difference images for the candidate extra dips (out-of-dip minus in-dip)."""
from __future__ import annotations

import numpy as np
from astropy.io import fits

import triple_lib as tl

CUT = tl.OUT / "cutouts"
CAND = [
    ("421256472", 65, 3094.42, 3094.80),
    ("421256472", 101, 4103.52, 4103.75),
    ("353151196", 54, 2790.09, 2790.28),
    ("353151196", 81, 3526.30, 3526.45),
]

for tic, sec, a, b in CAND:
    f = CUT / tic / f"s{sec:04d}.fits"
    with fits.open(f) as h:
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"], int)
        img = np.asarray(d["FLUX"], float)
    ok = np.isfinite(t) & np.isfinite(img).all(axis=(1, 2))
    ind = ok & (t >= a) & (t <= b)
    out = ok & (t >= a - 1.5) & (t <= b + 1.5) & ~((t >= a - 0.05) & (t <= b + 0.05))
    # also exclude pair eclipses from out: use pair ephemeris
    EPH = {"421256472": (1630.90650, 2.32455533),
           "270848701": (1551.81068, 0.45415990),
           "353151196": (1683.87546, 2.77532231)}
    T0, P = EPH[tic]
    ph = ((t - T0) / P) % 1.0
    if tic == "353151196":
        ecl = (ph < 0.045) | (ph > 0.955) | ((ph > 0.445) & (ph < 0.535))
    else:
        ecl = (ph < 0.03) | (ph > 0.97)
    out &= ~ecl
    print(f"\n===== {tic} s{sec} dip [{a},{b}] n_in={ind.sum()} n_out={out.sum()}")
    im_in = np.median(img[ind], axis=0)
    im_out = np.median(img[out], axis=0)
    diff = im_out - im_in
    print("difference image (out-in), rounded:")
    print(np.round(diff).astype(int))
    pos = np.clip(diff, 0, None)
    yy, xx = np.mgrid[0:11, 0:11]
    tot = pos.sum()
    cx = (pos * xx).sum() / tot
    cy = (pos * yy).sum() / tot
    print(f"positive-diff centroid = ({cx:.2f},{cy:.2f}) total={tot:.0f} peak at "
          f"{np.unravel_index(np.argmax(diff), diff.shape)} value {diff.max():.0f}")
    # matched-filter centroid using the target PSF? simple: 3x3 around max
    iy, ix = np.unravel_index(np.argmax(diff), diff.shape)
    print(f"peak pixel = ({ix},{iy})")
