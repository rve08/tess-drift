"""Look at the QLP SAP_FLUX of the two candidates by orbital phase."""
from astropy.io import fits
import glob
import numpy as np

PAR = {"C": (299.1096473811832, 1066.9315845819356),
       "W": (308.42112979300754, 944.38583502702)}
for tag in ("C", "W"):
    P, T = PAR[tag]
    print("=" * 25, tag)
    allt, allf, alls = [], [], []
    for f in sorted(glob.glob(f"cache/giant/tess/{tag}/*.fits")):
        h = fits.open(f)
        x = h[1].data
        hd = h[0].header
        sec = int(hd["SECTOR"])
        t = np.array(x["TIME"], float)
        y = np.array(x["SAP_FLUX"], float)
        q = np.array(x["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        med = np.median(y)
        ph = ((t - T) / P + 0.5) % 1 - 0.5
        print(f"-- S{sec}: n {len(t)} t {t.min():.2f}..{t.max():.2f} phase {ph.min():+.3f}..{ph.max():+.3f} med {med:.1f}")
        # 30 phase-ish time bins within the sector
        bins = np.linspace(t.min(), t.max(), 15)
        for a, b in zip(bins[:-1], bins[1:]):
            s = (t >= a) & (t < b)
            if s.sum() > 2:
                print(f"   t {a:7.2f}-{b:7.2f} ph {((a-T)/P+0.5)%1-0.5:+.3f} n {s.sum():4d} med {np.median(y[s])/med:.4f} min {y[s].min()/med:.4f}")
        # lowest 10 points
        lo = np.argsort(y)[:8]
        print("   lowest:", [(round(float(t[i]), 2), round(float(y[i]/med), 4), round(float(ph[i]), 3)) for i in lo])
        # phase-binned medians (all data)
        allt.append(t); allf.append(y / med); alls.append(np.full(len(t), sec))
        h.close()
    if not allt:
        continue
    t = np.concatenate(allt); y = np.concatenate(allf); s = np.concatenate(alls)
    ph = ((t - T) / P + 0.5) % 1 - 0.5
    print("global phase bins (all sectors, quality 0):")
    for a in np.arange(-0.5, 0.5, 0.05):
        m = (ph >= a) & (ph < a + 0.05)
        if m.sum():
            print(f"  {a:+.2f}..{a+0.05:+.2f} n={m.sum():6d} med={np.median(y[m]):.4f} p10={np.percentile(y[m],10):.4f}")
