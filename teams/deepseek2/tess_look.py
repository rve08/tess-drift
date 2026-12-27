"""First look at the TESS-SPOC FFI light curves of TIC 158631654."""
from __future__ import annotations

import glob
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
FILES = sorted(glob.glob(str(TEAM / "cache" / "lc" / "*tess-spoc*.fits")))

# Gaia DR4 EclipsingSpectroSB1 ephemeris (for orientation only; timing is redone)
P = 1.7870458807155059
TP_2010 = -0.4486327906065082
T0 = TP_2010 - 1802.5 - 0.001871320427631884  # primary mid-eclipse, BTJD


def load(path):
    h = fits.open(path)
    d = h[1].data
    t = np.asarray(d["TIME"], float)
    q = np.asarray(d["QUALITY"], int)
    out = {"sector": int(h[0].header.get("SECTOR", 0))}
    for col in ["PDCSAP_FLUX", "SAP_FLUX"]:
        y = np.asarray(d[col], float)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        out[col] = (t[m], y[m])
    out["nrows"] = len(t)
    out["nq0"] = int(np.sum(q == 0))
    out["cadence_s"] = float(np.nanmedian(np.diff(t)) * 86400)
    return out


def phase(t, P=P, T0=T0):
    return ((t - T0) / P + 0.5) % 1.0 - 0.5


if __name__ == "__main__":
    rows = []
    for f in FILES:
        z = load(f)
        s = z["sector"]
        t, y = z["PDCSAP_FLUX"]
        y = y / np.nanmedian(y)
        ph = phase(t)
        in_ecl = np.abs(ph) < 0.05
        oot = (np.abs(ph) > 0.12) & (np.abs(ph) < 0.4)
        # binned profile near primary and secondary
        sec = np.abs(((t - T0) / P) % 1 - 0.5) < 0.03
        rows.append(
            dict(
                sector=s,
                cadence_s=round(z["cadence_s"], 1),
                nq0=z["nq0"],
                tmin=np.nanmin(t),
                tmax=np.nanmax(t),
                flux_med=np.nanmedian(y),
                rms_oot=np.nanstd(y[oot]),
                prim_min=np.nanpercentile(y[in_ecl], 1) if in_ecl.sum() else np.nan,
                sec_min=np.nanpercentile(y[sec], 1) if sec.sum() else np.nan,
                n_primary=int(np.sum(np.abs(ph) < 0.025)),
                n_secondary=int(np.sum(np.abs(((t - T0) / P) % 1 - 0.5) < 0.025)),
            )
        )
        print(rows[-1])
    pd.DataFrame(rows).to_csv(TEAM / "tess_sector_quicklook.csv", index=False)
    # combined folded profile from 200s sectors only
    allp, ally = [], []
    for f in FILES:
        z = load(f)
        if z["cadence_s"] < 400:
            t, y = z["PDCSAP_FLUX"]
            allp.append(phase(t))
            ally.append(y / np.nanmedian(y))
    p = np.concatenate(allp)
    y = np.concatenate(ally)
    edges = np.linspace(-0.5, 0.5, 201)
    idx = np.digitize(p, edges) - 1
    prof = []
    for k in range(200):
        m = idx == k
        if m.sum():
            prof.append((0.5 * (edges[k] + edges[k + 1]), np.median(y[m]), len(y[m])))
    prof = pd.DataFrame(prof, columns=["phase", "rel_flux", "n"])
    prof.to_csv(TEAM / "tess_fold_profile_200s.csv", index=False)
    print("\nfolded profile (200 s sectors):")
    print(prof.iloc[::10].to_string(index=False))
    print("depth primary approx", 1 - prof.loc[np.abs(prof.phase) < 0.02, "rel_flux"].min())
    print("depth secondary approx", 1 - prof.loc[np.abs(np.abs(prof.phase) - 0.5) < 0.02, "rel_flux"].min())
