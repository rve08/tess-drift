"""Search the TESS light curve, after masking the known 1.78705-d eclipses,
for another periodic eclipse sequence or for flares.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

TEAM = pathlib.Path(__file__).resolve().parent
LC = TEAM / "cache" / "lc"
OC = pd.read_csv(TEAM / "tess_oc_pdcsap.csv")
P = OC.loc[OC.type == "p", "cycle"].pipe(lambda x: 0)  # placeholder
P_MAIN = 1.787045262
T0_MAIN = -1802.668830


def load_clean():
    out = []
    for f in sorted(LC.glob("*tess-spoc*.fits")):
        h = fits.open(f)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d["PDCSAP_FLUX"], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        sec = int(h[0].header["SECTOR"])
        cad = np.median(np.diff(t)) * 86400
        ph = ((t - T0_MAIN) / P_MAIN) % 1
        in_ecl = (ph < 0.065) | (ph > 0.935) | (np.abs(ph - 0.5) < 0.065)
        oot = ~in_ecl
        y = y / np.median(y[oot])
        out.append(dict(sector=sec, t=t[oot], y=y[oot], cadence=cad))
    return out


def flare_search(sectors):
    rows = []
    for z in sectors:
        # robust scatter around a slow running median
        y = z["y"].copy()
        t = z["t"]
        # running median on ~1 h windows (by number of points)
        win = max(11, int(round(3600.0 / z["cadence"])) | 1)
        s = pd.Series(y).rolling(win, center=True, min_periods=3).median().to_numpy()
        r = y - s
        mad = 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))
        sig = r / mad
        # count positive runs above 5 sigma
        hi = sig > 5
        n_hi = int(hi.sum())
        # a flare = at least two consecutive 200-s or one very high point (>8 sigma)
        runs = []
        if n_hi:
            idx = np.flatnonzero(hi)
            starts = idx[np.r_[True, np.diff(idx) > 2]]
            for st in starts:
                # take points within 3 cadences
                m = (idx >= st) & (idx <= st + 10)
                runs.append((float(t[idx[m][0]]), float(sig[idx[m]].max()), int(m.sum())))
        rows.append(dict(sector=z["sector"], n=len(t), mad_pct=mad * 100, n_gt5=n_hi,
                         n_gt8=int((sig > 8).sum()), max_sig=float(sig.max()),
                         runs=str(runs[:8])))
    return pd.DataFrame(rows)


def bls_search(sectors):
    """Per-sector BLS on the leftover light curve."""
    periods = np.exp(np.linspace(np.log(0.25), np.log(12.0), 900))
    durations = np.array([0.004, 0.008, 0.015, 0.03, 0.06, 0.12, 0.20])
    all_rows = []
    best = {}
    for z in sectors:
        t, y = z["t"], z["y"]
        bls = BoxLeastSquares(t, y)
        res = bls.power(periods, durations, objective="likelihood")
        i = np.argmax(res.power)
        all_rows.append(dict(sector=z["sector"], n=len(t), P=float(res.period[i]),
                             dur=float(res.duration[i]), depth=float(res.depth[i]),
                             power=float(res.power[i]), t0=float(res.transit_time[i])))
        best[z["sector"]] = res
    return pd.DataFrame(all_rows)


def check_common(sectors, candidates, tol=0.002):
    """Fold all sectors at each candidate period and measure the depth coherence."""
    out = []
    for c in candidates:
        P = float(c)
        depths, snrs = [], []
        for z in sectors:
            ph = ((z["t"] - T0_MAIN) / P) % 1
            bls = BoxLeastSquares(z["t"], z["y"])
            # scan phase for best box of 0.04 phase wide
            edges = np.linspace(0, 1, 201)
            means = []
            for k in range(200):
                m = (ph >= edges[k]) & (ph < edges[k + 1])
                if m.sum() > 3:
                    means.append(np.mean(z["y"][m]) - 1.0)
            if means:
                de = -min(means)
                depths.append(de)
                sig = 1.4826 * np.median(np.abs(z["y"] - 1)) / np.sqrt(max(1, m.sum() / 10))
                snrs.append(de / sig)
        out.append(dict(P=P, n_sector_detected=sum(np.array(snrs) > 2), median_depth=np.median(depths) if depths else np.nan,
                        max_depth=np.max(depths) if depths else np.nan))
    return pd.DataFrame(out)


if __name__ == "__main__":
    secs = load_clean()
    print("leftover sectors", [(z["sector"], len(z["t"]), round(z["cadence"])) for z in secs])
    fl = flare_search(secs)
    print("\nFlare/upper-tail scan:")
    print(fl.to_string(index=False))
    fl.to_csv(TEAM / "leftover_flare_scan.csv", index=False)
    bl = bls_search(secs)
    print("\nPer-sector BLS best (random-systematics would also produce peaks):")
    print(bl.to_string(index=False))
    bl.to_csv(TEAM / "leftover_bls_per_sector.csv", index=False)
    # check the most common periods by scanning their phase in all sectors
    top = bl.sort_values("power", ascending=False).head(8)
    print("\nCross-sector phase checks for the top BLS periods:")
    cc = check_common(secs, top.P.to_numpy())
    print(cc.to_string(index=False))
    cc.to_csv(TEAM / "leftover_bls_crosscheck.csv", index=False)
