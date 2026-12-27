"""43-ds2-a: does TESS sector 34 show the ingress of the giant's fade?

Uses cached QLP sector 34 (only sector covering the ingress) and compares with
ASAS-SN in the identical phase interval.  Writes giant_solved_tess.json.
"""
import json, pathlib, glob
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
T = 1066.931585
P = 299.109647

def linfit(x, y, e=None):
    if e is None:
        e = np.ones_like(x)
    A = np.c_[np.ones_like(x), x - x.mean()]
    wt = 1 / e
    q, *_ = np.linalg.lstsq(A * wt[:, None], y * wt, rcond=None)
    r = y - A @ q
    chi2 = float(np.sum((r / e) ** 2)); n = len(x)
    cov = np.linalg.pinv((A * wt[:, None]).T @ (A * wt[:, None])) * chi2 / max(n - 2, 1)
    return dict(slope_per_day=float(q[1]), slope_err=float(np.sqrt(cov[1, 1])),
                const=float(q[0]), chi2=chi2, n=n)

def main():
    f = glob.glob(str(TEAM / "cache/giant/tess/C/hlsp_qlp*0034*.fits"))[0]
    d = fits.open(f)[1].data
    t = d["TIME"].astype(float); q = d["QUALITY"].astype(int)
    good = np.isfinite(t) & (q == 0)
    t = t[good]
    ph = ((t - T) / P + 0.5) % 1 - 0.5
    out = dict(n=len(t), qgood=int(good.sum()), tmin=float(t.min()), tmax=float(t.max()),
               ph_min=float(ph.min()), ph_max=float(ph.max()))
    for col in ("SAP_FLUX", "KSPSAP_FLUX", "KSPSAP_FLUX_SML", "KSPSAP_FLUX_LAG"):
        y = d[col][good].astype(float)
        med = float(np.median(y))
        yn = y / med
        out[col] = dict(median=med, rms=float(np.std(yn)), ptp=float(np.ptp(yn)),
                        line_all=linfit(t, yn),
                        line_last5=linfit(t[t > t.max() - 5], yn[t > t.max() - 5]),
                        line_last10=linfit(t[t > t.max() - 10], yn[t > t.max() - 10]))
        # 10 time bins
        bins = np.linspace(t.min(), t.max(), 13)
        rows = []
        for a, b in zip(bins[:-1], bins[1:]):
            s = (t >= a) & (t < b)
            rows.append(dict(tmid=0.5 * (a + b), phmid=float(((0.5 * (a + b) - T) / P + 0.5) % 1 - 0.5),
                             n=int(s.sum()), med=float(np.median(yn[s])), std=float(np.std(yn[s]))))
        out[col]["bins"] = rows
    # ASAS-SN in the same phase interval, lap by lap
    a = pd.read_csv(TEAM / "cache/giant/asassn_C.csv", comment="#", low_memory=False)
    a["t"] = a.bjd - 2457000.0
    for band in ("g", "V"):
        z = a[(a.band == band) & (a.detected == 1) & np.isfinite(a.mag)].copy()
        z["ph"] = ((z.t - T) / P + 0.5) % 1 - 0.5
        s = (z.ph >= ph.min()) & (z.ph <= ph.max())
        zz = z[s]
        k = np.round((zz.t - T) / P).astype(int)
        rows = []
        for kk in sorted(set(k)):
            q = zz[k == kk]
            if len(q) < 2:
                continue
            # split at median phase of the interval
            m0 = q[q.ph <= np.median(q.ph)]; m1 = q[q.ph > np.median(q.ph)]
            rows.append(dict(lap=int(kk), n=int(len(q)), tmid=float(np.median(q.t)),
                             ph_min=float(q.ph.min()), ph_max=float(q.ph.max()),
                             mag_first=float(np.median(m0.mag)), mag_last=float(np.median(m1.mag)),
                             dmag=float(np.median(m1.mag) - np.median(m0.mag))))
        # simple linear magnitude slope in this phase interval
        if len(zz) >= 5:
            lf = linfit(zz.t.to_numpy(), zz.mag.to_numpy())
        else:
            lf = None
        # compare medians of phases -0.113..-0.10 and -0.045..-0.033
        q0 = z[(z.ph >= -0.113) & (z.ph < -0.09)]
        q1 = z[(z.ph >= -0.05) & (z.ph <= -0.033)]
        out[f"asassn_{band}"] = dict(n_in_interval=int(s.sum()), per_lap=rows,
                                     mag_slope=lf,
                                     med_early=float(np.median(q0.mag)) if len(q0) else None,
                                     med_late=float(np.median(q1.mag)) if len(q1) else None,
                                     n_early=int(len(q0)), n_late=int(len(q1)),
                                     flux_ratio_late_early=float(10 ** (-0.4 * (np.median(q1.mag) - np.median(q0.mag)))) if len(q0) and len(q1) else None,
                                     dmag=float(np.median(q1.mag) - np.median(q0.mag)) if len(q0) and len(q1) else None)
        # also 1-day-binned ASAS-SN in interval to mimic TESS coverage
        bins = np.linspace(t.min(), t.max(), 13)
        rr = []
        for a0, b0 in zip(bins[:-1], bins[1:]):
            ss = (zz.t >= a0) & (zz.t < b0)
            rr.append(dict(tmid=float(0.5 * (a0 + b0)), phmid=float(((0.5 * (a0 + b0) - T) / P + 0.5) % 1 - 0.5),
                           n=int(ss.sum()), mag=float(np.median(zz.mag[ss])) if ss.sum() else None))
        out[f"asassn_{band}"]["time_bins"] = rr
    (TEAM / "giant_solved_tess.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps({k: v for k, v in out.items() if not isinstance(v, dict) or "bins" not in v}, indent=2, default=float)[:2000])
    for col in ("SAP_FLUX", "KSPSAP_FLUX", "KSPSAP_FLUX_SML", "KSPSAP_FLUX_LAG"):
        print("\n", col, "rms", out[col]["rms"], "line_all slope/day", out[col]["line_all"]["slope_per_day"],
              "+-", out[col]["line_all"]["slope_err"], "last10 slope", out[col]["line_last10"]["slope_per_day"],
              "+-", out[col]["line_last10"]["slope_err"])
        print("  bins:", [(round(r["phmid"], 3), round(r["med"], 5)) for r in out[col]["bins"]])
    for band in ("g", "V"):
        s = out[f"asassn_{band}"]
        print("\nASAS-SN", band, "n interval", s["n_in_interval"], "med early-late", s["med_early"], s["med_late"],
              "dmag", s["dmag"], "fluxratio", s["flux_ratio_late_early"], "slope", s["mag_slope"])
        print(" per lap:", [(r["lap"], r["n"], round(r["dmag"], 3)) for r in s["per_lap"]])
        print(" time bins:", [(round(r["phmid"], 3), r["n"], None if r["mag"] is None else round(r["mag"], 3)) for r in s["time_bins"]])

if __name__ == "__main__":
    main()
