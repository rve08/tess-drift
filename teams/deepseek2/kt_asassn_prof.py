"""Robust median phase profiles of ASAS-SN data around the nominal TESS ephemeris."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asassn
EPH = {"349202681": dict(P=9.0407883, T0=2235.51127, sep=0.44), "453535118": dict(P=3.47624, T0=3072.03181, sep=-0.5)}

for tic in ["349202681", "453535118"]:
    e = EPH[tic]; P, T0, sep = e["P"], e["T0"], e["sep"]
    d = load_asassn(tic, quality0=True)
    print("\n########", tic, "n", len(d))
    for band in ["g", "V"]:
        x = d[d.band == band].copy()
        # global robust outlier clip: use out-of-eclipse to define median & MAD
        ph = ((x.btjd - T0) / P + 0.5) % 1.0 - 0.5
        phs = ((x.btjd - (T0 + sep * P)) / P + 0.5) % 1.0 - 0.5
        oot = (np.abs(ph) > 0.08) & (np.abs(phs) > 0.08)
        med = np.median(x.mag[oot]); mad = 1.4826 * np.median(np.abs(x.mag[oot] - med))
        # allow eclipse up to 0.2 mag; reject > max(0.15,6*mad) deviations on faint side, >5 sigma bright side
        keep = (x.mag > med - 5 * mad) & (x.mag < med + 0.25)
        x = x[keep].copy()
        print("=== band", band, "n kept", len(x), "of", (d.band == band).sum(), "med", round(med, 4), "mad", round(mad, 4))
        ph = ph[keep].to_numpy(); phs = phs[keep].to_numpy()
        for label, pp, halfh in [("P", ph, 6.0), ("S", phs, 7.0)]:
            hrs = pp * P * 24
            m = np.abs(hrs) < halfh
            edges = np.linspace(-halfh, halfh, 25)
            idx = np.digitize(hrs[m], edges) - 1
            out = []
            for j in range(len(edges) - 1):
                q = idx == j
                if q.sum() >= 2:
                    dm = np.median(x.mag.to_numpy()[m][q]) - med
                    out.append("%5.2f(%2d)" % (dm * 100, q.sum()))
                else:
                    out.append("   .      ")
            print(" %s dmag(%%)(n) |%s|" % (label, " ".join(out)))
        # split by rough year groups to see alignment/depth
        year = 2000.0 + (x.btjd.to_numpy() + 7000.0 - 2451544.5) / 365.25
        for lo, hi in [(2000, 2018), (2018, 2021), (2021, 2023), (2023, 2026)]:
            m = (year >= lo) & (year < hi)
            if m.sum() < 5: continue
            hrs = ph[m] * P * 24
            # depth: median within |hrs|<0.5*HWHM_in_hours*1.1? use template HWHM from TESS
            hw = 3.6 if tic == "349202681" else 1.45
            inw = np.abs(hrs) < hw
            hrsS = phs[m] * P * 24
            inwS = np.abs(hrsS) < hw * (1.35 if tic == "349202681" else 1.0)
            print("   years %d-%d n=%4d  inP=%3d medP=%6.3f%%   inS=%3d medS=%6.3f%%" % (lo, hi, m.sum(), inw.sum(), (np.median(x.mag.to_numpy()[m][inw]) - med) * 100 if inw.sum() else np.nan, inwS.sum(), (np.median(x.mag.to_numpy()[m][inwS]) - med) * 100 if inwS.sum() else np.nan))
