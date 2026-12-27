import sys, glob
sys.path.insert(0, r"teams/claude/chat4/qlp_clock")
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
from astropy.io import fits
import odd_slow_lib as L

s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False)
r = s[s.tic == 239574473].iloc[0]
files = glob.glob(r"teams/deepseek/cache/odd_slow/lc/239574473/*.fits")
for f in files:
    if "s0055" in f or "s55" in f or "sector55" in f:
        print("file", f)
        with fits.open(f, memmap=False) as h:
            d = h[1].data
            print(d.columns.names)
            t = np.asarray(d["TIME"], float)
            print("TIME range", np.nanmin(t), np.nanmax(t))
            for c in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                if c in d.columns.names:
                    flux = np.asarray(d[c], float)
                    good = np.isfinite(t) & np.isfinite(flux) & (np.asarray(d["QUALITY"]) == 0) & (flux > 0)
                    print(c, "n", good.sum(), "med", np.median(flux[good]))
                    m = (t > 2815.4) & (t < 2816.4) & good
                    print("  raw t in 2815.4-2816.4 n", m.sum(), "min rel%", round(float((flux[m].min() / np.median(flux[good]) - 1) * 100), 2),
                          "mean rel%", round(float((flux[m].mean() / np.median(flux[good]) - 1) * 100), 2))
            if "CADENCENO" in d.columns.names:
                from qlp_time import true_time
                tt = true_time(55, np.asarray(d["CADENCENO"], float), float(r.ra), float(r.dec))
                print("true_time range", np.nanmin(tt), np.nanmax(tt))
                m = (tt > 2815.4) & (tt < 2816.4)
                print("  true t in window n", m.sum(), "raw mean in", round(float(t[m].mean()), 4), "true mean", round(float(tt[m].mean()), 4))
                # phase of eclipse in raw vs true
                for nm, tv in [("raw", t), ("true", tt)]:
                    ph = (tv / r.period) % 1
                    mm = np.isfinite(ph) & (np.abs((ph - 0.93 + 0.5) % 1 - 0.5) < 0.01)
                    print("   phase near .93", nm, mm.sum(), "mean flux rel%",
                          round(float((flux[mm].mean() / np.median(flux[good]) - 1) * 100), 2) if mm.sum() else None)
