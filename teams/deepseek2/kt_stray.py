"""48-ds2-0: stray-light / dilution diagnostics from the TESS files and fits.

Writes tess_sector_systematics.csv.
"""
from __future__ import annotations
import pathlib, sys
import numpy as np, pandas as pd
from astropy.io import fits
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess, ROOT

d = pd.read_csv(ROOT / "tess_sector_fits.csv")
rows = []
for tic in ["349202681", "453535118"]:
    recs = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=True)
    for rec in recs:
        prov, sec = rec["prov"], int(rec["sector"])
        bkg = rec.get("bkg", np.array([])) * 1.0
        bkg = bkg[np.isfinite(bkg)]
        r = dict(tic=tic, prov=prov, sector=sec, cadence_s=rec.get("texp", np.nan) * 86400, n=rec["n"],
                 bkg_med=float(np.median(bkg)) if len(bkg) else np.nan, bkg_p95=float(np.percentile(bkg, 95)) if len(bkg) else np.nan,
                 bkg_max=float(np.max(bkg)) if len(bkg) else np.nan)
        if prov == "TESS-SPOC":
            f = ROOT / "tess" / tic / rec["file"]
            with fits.open(f) as h:
                h1 = h[1].header
                r["CROWDSAP"] = h1.get("CROWDSAP"); r["FLFRCSAP"] = h1.get("FLFRCSAP")
            r["raw_med_pdcsap"] = rec.get("raw_median")
            r["raw_med_sap"] = rec.get("sap_median")
            r["pdc_over_sap_flux"] = rec.get("raw_median") / rec.get("sap_median") if rec.get("sap_median") else np.nan
        elif prov == "QLP":
            r["raw_med_sap"] = rec.get("raw_median")  # QLP SAP_FLUX is already normalised (median 1)
            f = ROOT / "tess" / tic / rec["file"]
            with fits.open(f) as h:
                hdr = h[0].header; h1 = h[1].header
                r["HDR_CROWDSAP"] = hdr.get("CROWDSAP", h1.get("CROWDSAP")); r["HDR_FLFRCSAP"] = hdr.get("FLFRCSAP", h1.get("FLFRCSAP"))
        # attach fits to primary-series kind only
        if prov == "TESS-SPOC":
            kind = "PDCSAP_FLUX"
        elif prov == "QLP":
            kind = "SAP_FLUX"
        elif prov == "TGLC":
            kind = "cal_psf_flux"
        ft = d[(d.tic.astype(str) == tic) & (d.prov == prov) & (d.sector == sec) & (d.kind == kind)]
        if len(ft):
            fr = ft.iloc[0]
            r.update(d_p=fr.d_p, d_s=fr.d_s, fwhm_p_h=fr.fwhm_p_h, fwhm_s_h=fr.fwhm_s_h, resid_sigma=fr.resid_sigma,
                     b0=fr.b0, b1=fr.b1, b2=fr.b2, t_span_d=fr.t_last - fr.t_first)
            # baseline fraction change over the sector from quadratic
            tmean = fr.tmean
            dt1 = fr.t_first - tmean; dt2 = fr.t_last - tmean
            r["baseline_change_frac"] = (fr.b1 * (dt2 - dt1) + fr.b2 * (dt2 ** 2 - dt1 ** 2)) / fr.b0
        rows.append(r)
out = pd.DataFrame(rows)
out.to_csv(ROOT / "tess_sector_systematics.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
for tic in ["349202681", "453535118"]:
    x = out[out.tic == tic]
    print("=====", tic)
    print(x[["prov", "sector", "cadence_s", "d_p", "d_s", "fwhm_p_h", "fwhm_s_h", "raw_med_sap", "raw_med_pdcsap", "pdc_over_sap_flux", "CROWDSAP", "FLFRCSAP", "bkg_med", "bkg_p95", "bkg_max", "baseline_change_frac", "resid_sigma"]].to_string(index=False, float_format=lambda v: "%.5g" % v))
print("saved")
