"""57-ds3-a: per-season Gaia BP/G/RP and ASAS-SN g/V colours (C1)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
P, T0 = 3.16320079, 1494.186042

# ---- Gaia epoch photometry, out-of-eclipse, per calendar year
g = pd.read_csv(D / "gaia" / "EPOCH_PHOTOMETRY.csv")
g["btjd"] = g.g_obs_time - 1802.5
g["ph"] = ((g.btjd - T0) / P) % 1
d0 = np.minimum(g.ph, 1 - g.ph)
ds = np.abs(g.ph - 0.5)
g["oot"] = (d0 > 0.035) & (ds > 0.035)
g["year"] = (2010 + g.g_obs_time / 365.25).astype(int)
rows = []
for yr, gg in g[g.oot].groupby("year"):
    n = len(gg)
    for band, col in [("G", "g_mag"), ("BP", "bp_mag"), ("RP", "rp_mag")]:
        v = gg[col].dropna()
        if len(v):
            rows.append(dict(source="Gaia", year=int(yr), band=band, n=len(v), median=float(v.median()),
                             scatter=float(v.std()), sem=float(1.253 * v.std() / np.sqrt(len(v)))))
    bp = (gg.bp_mag - gg.rp_mag).dropna()
    gr = (gg.g_mag - gg.rp_mag).dropna()
    bg = (gg.bp_mag - gg.g_mag).dropna()
    for name, v in [("BP-RP", bp), ("G-RP", gr), ("BP-G", bg)]:
        if len(v):
            rows.append(dict(source="Gaia", year=int(yr), band=name, n=len(v), median=float(v.median()),
                             scatter=float(v.std()), sem=float(1.253 * v.std() / np.sqrt(len(v)))))
gd = pd.DataFrame(rows)

# ---- ASAS-SN clean g/V, OOT, per calendar year
raw = open(D / "asassn" / "asassn_47522728_lc.csv", encoding="utf8", errors="replace").read().splitlines()
h = [i for i, l in enumerate(raw) if not l.startswith("#")][0]
a = pd.read_csv(D / "asassn" / "asassn_47522728_lc.csv", skiprows=h)
a = a[(a.quality == 0) & (a.detected == 1) & np.isfinite(a.mag) & (a.mag > 0)
      & np.isfinite(a.mag_err) & (a.mag_err > 0)].copy()
a["btjd"] = a.bjd - 2457000.0
a["year"] = (2010 + (a.bjd - 2455197.5) / 365.25).astype(int)
a["ph"] = ((a.btjd - T0) / P) % 1
a["oot"] = (np.minimum(a.ph, 1 - a.ph) > 0.05) & (np.abs(a.ph - 0.5) > 0.05)
arows = []
for (yr, band), gg in a[a.oot].groupby(["year", "band"]):
    n = len(gg)
    arows.append(dict(source="ASAS-SN", year=int(yr), band=band, n=n, median=float(gg.mag.median()),
                      scatter=float(gg.mag.std()), sem=float(1.253 * gg.mag.std() / np.sqrt(n))))
ad = pd.DataFrame(arows)

print("=== Gaia out-of-eclipse seasonal medians")
for band in ["G", "BP", "RP", "BP-RP", "G-RP", "BP-G"]:
    x = gd[gd.band == band].sort_values("year")
    if len(x) < 2:
        continue
    w = 1 / x["sem"].values ** 2
    mean = np.sum(w * x["median"].values) / w.sum()
    e = 1 / np.sqrt(w.sum())
    chi2 = np.sum(w * (x["median"].values - mean) ** 2)
    print(band, "mean", round(mean, 4), "+-", round(e, 4), "range", round(x["median"].max() - x["median"].min(), 4),
          "chi2", round(chi2, 1), "/", len(x) - 1)
    print(x[["year", "n", "median", "sem"]].to_string(index=False, float_format=lambda v: f"{v:.4f}"))

print("\n=== ASAS-SN out-of-eclipse seasonal medians")
for band in ["g", "V"]:
    x = ad[ad.band == band].sort_values("year")
    print(band)
    print(x[["year", "n", "median", "scatter", "sem"]].to_string(index=False, float_format=lambda v: f"{v:.4f}"))

# colour g-V in the overlap year 2018
gg = a[(a.oot) & (a.year == 2018)]
print("\nASAS-SN 2018 median g-V:", gg[gg.band == "g"].mag.median() - gg[gg.band == "V"].mag.median(),
      "n g,V", (gg.band == "g").sum(), (gg.band == "V").sum())

# correlation of Gaia seasonal G and BP-RP
G = gd[gd.band == "G"].set_index("year")
C = gd[gd.band == "BP-RP"].set_index("year")
j = G.join(C, lsuffix="_G", rsuffix="_C").dropna()
print("\nGaia G vs BP-RP by season:")
print(j[["median_G", "median_C"]].to_string())
if len(j) >= 3:
    print("corr", np.corrcoef(j.median_G, j.median_C)[0, 1])
gd.to_csv(D / "colour_gaia.csv", index=False)
ad.to_csv(D / "colour_asassn.csv", index=False)
