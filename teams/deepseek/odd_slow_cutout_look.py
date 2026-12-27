import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
from astropy.io import fits
import odd_slow_diffimg as DI

s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False)
a = pd.read_csv("teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("tic")
for tic, sec in [(258973039, 84), (121310961, 65)]:
    f = rf"teams/deepseek/cache/odd_slow/cutouts/{tic}/sector_{sec}.fits"
    r = a.loc[tic]; sr = s[s.tic == tic].iloc[0]
    ra0, dec0 = float(sr.ra), float(sr.dec)
    with fits.open(f, memmap=False) as h:
        hd = h[1].header; d = h[1].data
        t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"]).astype(int)
        F = np.asarray(d["FLUX"], float)
    w = DI.make_wcs(hd)
    good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
    tg, Fg = t[good], F[good]
    ph = (tg / r.P_slow) % 1; dp = DI.wrap(ph - r.s_phase); half = max(int(r.s_width), 2) / 200 / 2
    inw = np.abs(dp) < half; out = (np.abs(dp) > 2.5 * half) & (np.abs(dp) < 0.25)
    diff = Fg[inw].mean(axis=0) - np.median(Fg[out], axis=0)
    px, py = [float(v) for v in w.all_world2pix(ra0, dec0, 0)]
    print("=== TIC", tic, "sector", sec, "shape", diff.shape, "target pix", px, py)
    print("target local diff (5x5):")
    ix, iy = int(round(px)), int(round(py))
    for yy in range(iy + 2, iy - 3, -1):
        print(" ".join(f"{diff[yy, xx]:8.1f}" for xx in range(ix - 2, ix + 3)))
    flat = np.argsort(diff.ravel())[:15]
    print("most negative pixels:")
    for k in flat:
        yy, xx = np.unravel_index(k, diff.shape)
        sky = w.all_pix2world([[xx, yy]], 0)[0]
        sep = 3600 * np.hypot((sky[0] - ra0) * np.cos(np.radians(dec0)), sky[1] - dec0)
        print("  ", xx, yy, round(float(diff[yy, xx]), 1), "sep_arcsec", round(float(sep), 1),
              "ra", round(float(sky[0]), 5), "dec", round(float(sky[1]), 5))
    # aperture sums at target vs neighbours listed from TIC table
    neigh = [(258973039, ra0, dec0), (600301837, 10.444154, 36.149483), (258973036, 10.439464, 36.145488), (258973046, 10.435959, 36.153254)] if tic == 258973039 else [(121310961, ra0, dec0), (1173522425, 225.146042, -40.159719), (121310947, 225.144356, -40.161391), (121310953, 225.147694, -40.160312), (121310959, 225.137503, -40.158205)]
    yy, xx = np.indices(diff.shape)
    for name, ra, dec in neigh:
        x, y = w.all_world2pix(ra, dec, 0)
        for rad in (1.0, 1.5, 2.0):
            m = np.hypot(xx - x, yy - y) <= rad
            print("  aperture", name, "rad", rad, "n_pix", int(m.sum()), "diff_sum", round(float(diff[m].sum()), 1))
