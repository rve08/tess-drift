"""Exploration of ASAS-3 target light curves folded with TESS ephemeris."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asas3
OUT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
TARGET = {"349202681": "073723-2257.1", "453535118": "134152-5547.3"}
for tic in ["349202681", "453535118"]:
    d = load_asas3(tic, TARGET[tic])
    print("\n########", tic, TARGET[tic], "n good", len(d))
    if len(d) == 0:
        continue
    print(" range HJD", d.HJD.min(), d.HJD.max(), "btjd", d.btjd.min(), d.btjd.max())
    print(" mag mean/std/median/min/max", np.round([d.MAG_0.mean(), d.MAG_0.std(), d.MAG_0.median(), d.MAG_0.min(), d.MAG_0.max()], 4))
    print(" mer median/percentiles", np.round(np.percentile(d.MER_0, [5, 25, 50, 75, 95]), 4))
    print(" grades", d.GRADE.value_counts().to_dict(), "datasets", d.dataset.nunique())
    year = 2000.0 + (d.HJD.to_numpy() - 2451544.5) / 365.25
    d["year"] = year
    print(" per year counts", pd.Series(np.floor(year).astype(int)).value_counts().sort_index().to_dict())
    # robust scatter
    med = np.median(d.MAG_0); mad = 1.4826 * np.median(np.abs(d.MAG_0 - med))
    print(" med", round(med, 4), "mad sigma", round(mad, 4))
    if tic == "349202681":
        P = 9.0407883; T0 = 2235.51127; sep = [4.058566, -0.0007386, 9.8007e-07]; T0s7 = 1494.15269
        ph = ((d.btjd.to_numpy() - T0) / P + 0.5) % 1.0 - 0.5
        tp_near = d.btjd.to_numpy() - ph * P
        ns7 = (tp_near - T0s7) / P
        s = sep[0] + sep[1] * ns7 + sep[2] * ns7 ** 2
        phs = ((d.btjd.to_numpy() - (tp_near + s)) / P + 0.5) % 1.0 - 0.5
        print(" sep range extrapolated", s.min(), s.max(), " phase_sep", (s / P).min(), (s / P).max())
        halfh = (7.5, 10.0)
    else:
        P = 3.47624; T0 = 3072.03181
        ph = ((d.btjd.to_numpy() - T0) / P + 0.5) % 1.0 - 0.5
        phs = ((d.btjd.to_numpy() - (T0 - P / 2)) / P + 0.5) % 1.0 - 0.5
        halfh = (3.0, 3.0)
    for tag, pp, hh in [("P", ph, halfh[0]), ("S", phs, halfh[1])]:
        hrs = pp * P * 24
        m = np.abs(hrs) < hh
        edges = np.linspace(-hh, hh, 21)
        idx = np.digitize(hrs[m], edges) - 1
        vals = []
        for j in range(20):
            q = idx == j
            if q.sum() >= 2:
                vals.append("%+.3f(%2d)" % ((np.median(d.MAG_0.to_numpy()[m][q]) - med), q.sum()))
            else:
                vals.append("   .     ")
        print(" %s dmag(%%)(n) |%s|" % (tag, " ".join(vals)))
        print("   counts in window %d of %d" % (m.sum(), len(d)))
    # per-year box in-eclipse counts
    for y in sorted(set(np.floor(year).astype(int))):
        m = np.floor(year).astype(int) == y
        hrs = ph[m] * P * 24
        hw = (3.7 if tic == "349202681" else 1.45)
        inw = np.abs(hrs) < hw
        hrsS = phs[m] * P * 24
        inwS = np.abs(hrsS) < hw * (1.3 if tic == "349202681" else 1.0)
        print("  year %d n=%4d inP=%3d medPdmag=%+.4f  inS=%3d medSdmag=%+.4f  medall=%.4f" % (y, m.sum(), inw.sum(), np.median(d.MAG_0.to_numpy()[m][inw]) - med if inw.sum() else np.nan, inwS.sum(), np.median(d.MAG_0.to_numpy()[m][inwS]) - med if inwS.sum() else np.nan, np.median(d.MAG_0.to_numpy()[m])))
