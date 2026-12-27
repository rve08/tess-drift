"""TGLC calibrated PSF flux for C sectors 7 and 8: does it show the QLP SAP dips?"""
from astropy.io import fits
import glob
import numpy as np

P, T = 299.1096473811832, 1066.9315845819356
for f in sorted(glob.glob("cache/giant/tess/C/*tglc*.fits")):
    h = fits.open(f); x = h[1].data
    t = np.array(x["time"], float)
    print("=" * 20, f.split("_")[-3], len(t))
    for c in ("cal_psf_flux", "cal_aper_flux", "psf_flux"):
        y = np.array(x[c], float)
        tf = np.array(x["TESS_flags"], int); gf = np.array(x["TGLC_flags"], int)
        for lab, q in (("raw", np.ones(len(t), bool)), ("tf0", tf == 0), ("both0", (tf == 0) & (gf == 0))):
            m = np.isfinite(t) & np.isfinite(y) & q
            med = np.median(y[m]); r = y[m] / med
            print(f"  {c:15s} {lab:6s} n {m.sum():4d} std {np.std(r):.4f} min {r.min():.4f} max {r.max():.4f}")
        # binned profile using raw flags
        m = np.isfinite(t) & np.isfinite(y) & (tf == 0)
        tt, yy = t[m], y[m] / np.median(y[m])
        bins = np.linspace(tt.min(), tt.max(), 15)
        for a, b in zip(bins[:-1], bins[1:]):
            s = (tt >= a) & (tt < b)
            if s.sum() > 2:
                print(f"    {c} t {a:7.2f}-{b:7.2f} ph {((a-T)/P+0.5)%1-0.5:+.3f} n {s.sum():4d} med {np.median(yy[s]):.4f} min {yy[s].min():.4f}")
    h.close()
