"""48-ds2-0: trend statistics for all telescopes.  Writes trend_stats.csv and
prints a compact table for the report."""
from __future__ import annotations
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asassn, ROOT

OUT = ROOT.parent.parent / "trend_stats.csv"


def wls(x, y, e):
    x = np.asarray(x, float); y = np.asarray(y, float); e = np.asarray(e, float)
    m = np.isfinite(x) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    x, y, e = x[m], y[m], e[m]
    if len(x) < 2:
        return dict(n=len(x), slope=np.nan, e_slope=np.nan, sig=np.nan, mean=np.nan, e_mean=np.nan, chi2red=np.nan)
    W = 1.0 / e ** 2
    S = W.sum(); Sx = (W * x).sum(); Sy = (W * y).sum(); Sxx = (W * x * x).sum(); Sxy = (W * x * y).sum()
    det = S * Sxx - Sx * Sx
    b = (S * Sxy - Sx * Sy) / det
    a = (Sy - b * Sx) / S
    eb = np.sqrt(S / det)
    mean = Sy / S; emean = 1 / np.sqrt(S)
    chi2 = np.sum(W * (y - (a + b * x)) ** 2)
    return dict(n=len(x), slope=b, e_slope=eb, sig=b / eb, mean=mean, e_mean=emean, chi2red=chi2 / max(len(x) - 2, 1))


rows = []
def add(tic, source, quantity, series, x, y, e, unit):
    st = wls(x, y, e)
    r = dict(tic=tic, source=source, quantity=quantity, series=series, unit=unit, x_min=float(np.nanmin(x)), x_max=float(np.nanmax(x)))
    r.update(st)
    rows.append(r)
    print("%-9s %-22s %-9s %-22s n=%d slope=%+.6g+-%.3g (%+.1f sig) mean=%.6g+-%.3g unit=%s/10yr? raw %s" % (
        tic, source, quantity, series, st["n"], st["slope"], st["e_slope"], st["sig"], st["mean"], st["e_mean"], unit, unit), flush=True)

d = pd.read_csv(ROOT / "tess_sector_fits.csv"); d["tic"] = d.tic.astype(str)

def tess_series(tic, prov, kinds, sectors=None, exclude_sectors=None):
    x = d[(d.tic == tic) & (d.prov == prov) & (d.kind.isin(kinds))]
    if sectors is not None:
        x = x[x.sector.isin(sectors)]
    if exclude_sectors is not None:
        x = x[~x.sector.isin(exclude_sectors)]
    return x.sort_values("sector")

# ---------------- TESS 349202681
for kind in ["SAP_FLUX", "KSPSAP_FLUX", "DET_FLUX"]:
    x = tess_series("349202681", "QLP", [kind])
    if len(x) == 0: continue
    t = x.tmean.to_numpy(float)
    add("349202681", "TESS QLP " + kind, "primary depth", "S7,34,61,88", t, x.d_p, x.e_d_p, "frac")
    add("349202681", "TESS QLP " + kind, "secondary depth", "S7,34,61,88", t, x.d_s, x.e_d_s, "frac")
    add("349202681", "TESS QLP " + kind, "primary FWHM", "S7,34,61,88", t, x.fwhm_p_h, x.e_fwhm_p_h, "h")
    add("349202681", "TESS QLP " + kind, "secondary FWHM", "S7,34,61,88", t, x.fwhm_s_h, x.e_fwhm_s_h, "h")
x = d[(d.tic == "349202681") & (d.prov == "TGLC")]
for kind in ["cal_psf_flux", "cal_aper_flux"]:
    y = x[x.kind == kind]
    if len(y): print("349202681 TGLC S7 %s: dp=%.4f ds=%.4f FWHMp=%.3f FWHMs=%.3f" % (kind, y.d_p.iloc[0], y.d_s.iloc[0], y.fwhm_p_h.iloc[0], y.fwhm_s_h.iloc[0]))

# ---------------- TESS 453535118
for prov, kind, name, secs in [("TESS-SPOC", "PDCSAP_FLUX", "TESS-SPOC PDCSAP", [11, 38, 65]),
                               ("TESS-SPOC", "SAP_FLUX", "TESS-SPOC SAP", [11, 38, 65]),
                               ("QLP", "SAP_FLUX", "QLP SAP all", [11, 38, 65, 99, 100, 101, 102]),
                               ("QLP", "SAP_FLUX", "QLP SAP S11-65", [11, 38, 65]),
                               ("QLP", "KSPSAP_FLUX", "QLP KSPSAP early", [11, 38]),
                               ("QLP", "DET_FLUX", "QLP DET late", [65, 99, 100, 101, 102])]:
    x = tess_series("453535118", prov, [kind], sectors=secs)
    if len(x) < 2: continue
    t = x.tmean.to_numpy(float)
    add("453535118", name, "primary depth", ",".join(map(str, secs)), t, x.d_p, x.e_d_p, "frac")
    add("453535118", name, "secondary depth", ",".join(map(str, secs)), t, x.d_s, x.e_d_s, "frac")
    add("453535118", name, "primary FWHM", ",".join(map(str, secs)), t, x.fwhm_p_h, x.e_fwhm_p_h, "h")
    add("453535118", name, "secondary FWHM", ",".join(map(str, secs)), t, x.fwhm_s_h, x.e_fwhm_s_h, "h")

# hybrid widths: TESS-SPOC PDCSAP S11,38,65 + QLP SAP S99-102
a = tess_series("453535118", "TESS-SPOC", ["PDCSAP_FLUX"], sectors=[11, 38, 65])
b = tess_series("453535118", "QLP", ["SAP_FLUX"], sectors=[99, 100, 101, 102])
h = pd.concat([a, b]).sort_values("sector")
t = h.tmean.to_numpy(float)
add("453535118", "TESS hybrid SPOC+QLP", "primary FWHM", "SPOC11/38/65+QLP99-102", t, h.fwhm_p_h, h.e_fwhm_p_h, "h")
add("453535118", "TESS hybrid SPOC+QLP", "secondary FWHM", "SPOC11/38/65+QLP99-102", t, h.fwhm_s_h, h.e_fwhm_s_h, "h")

# ---------------- ASAS-SN local fits
lf = pd.read_csv(ROOT / "asassn_local_fits.csv")
# per band/season robust OOT scatter from the ASAS-SN data
for tic in ["349202681", "453535118"]:
    dall = load_asassn(tic, quality0=True)
    for band in ["g", "V"]:
        x = dall[dall.band == band].copy().sort_values("btjd").reset_index(drop=True)
        ts = np.sort(x.btjd.to_numpy(float)); br = np.where(np.diff(ts) > 60.0)[0]
        starts = np.r_[ts[0], ts[br + 1]]
        x["sid"] = np.searchsorted(starts, x.btjd.to_numpy(float), side="right") - 1
        for which, q, qname in [("P", "primary depth", "depth_p_mag"), ("S", "secondary depth", "depth_s_mag")]:
            f = lf[(lf.tic.astype(str) == tic) & (lf.band == band) & (lf.which == which)].copy()
            f = f[(f.n_in >= 5) & (f.depth_mag > 0) & (f.depth_mag / f.e_depth_mag > 3)].sort_values("t_mean")
            if len(f) == 0: continue
            # robust error from seasonal scatter
            sig_s = []
            for _, rr in f.iterrows():
                sub = x[x.sid == rr.season]
                m = sub.mag.to_numpy(float)
                med = np.median(m); mad = 1.4826 * np.median(np.abs(m - med))
                sig_s.append(max(mad, 0.005))
            f["sig_oot"] = sig_s
            f["e_robust"] = f.sig_oot * (f.e_depth_mag / f.resid_sig)   # e = sig/sqrt(S2); S2 from stored resid_sig/e
            add(tic, "ASAS-SN " + band, qname, "local per-season template", f.t_mean, f.depth_mag, f.e_robust, "mag")
            f[["season", "t_mean", "depth_mag", "e_depth_mag", "e_robust", "sig_oot", "shift_h", "n_in", "snr"]].to_csv(ROOT / f"asassn_{tic}_{band}_{which}_trend.csv", index=False)

# ---------------- ASAS-3 453535118 seasonal
s3 = pd.read_csv(ROOT / "asas3" / "asas3_453535118_seasons.csv")
s3 = s3[(s3.n_p_in >= 2) & (s3.n >= 20)]
tmid = (s3.t_start + s3.t_end) / 2
for col, ecol, name in [("A_p_mag", "e_A_p_mag", "primary depth"), ("A_s_mag", "e_A_s_mag", "secondary depth")]:
    add("453535118", "ASAS-3 V 2000-2009", name, "per-season global ephemeris", tmid, s3[col], s3[ecol], "mag")

pd.DataFrame(rows).to_csv(OUT, index=False)
print("saved", OUT)
# print key summary numbers
print("\nKEY per-band ASAS-SN g primary means: ")
for tic in ["349202681", "453535118"]:
    a = lf[(lf.tic.astype(str) == tic) & (lf.band == "g") & (lf.which == "P") & (lf.n_in >= 5) & (lf.depth_mag / lf.e_depth_mag > 3)]
    print(tic, a[["season", "t_mean", "depth_mag", "e_depth_mag", "n_in"]].round(4).to_dict("records"))
