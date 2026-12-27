"""48-ds2-0: per-sector eclipse fits for all TESS series of both targets.

Primary series: TESS-SPOC PDCSAP where available, else QLP SAP_FLUX.
Cross-checks: TESS-SPOC SAP_FLUX, QLP alternative aperture, TGLC PSF/aperture.
Shape exponents fixed per star (349: 4.0/4.0; 453: 2.55/2.55), calibrated from free-p fits.
Saves tess_sector_fits.csv after every series.
"""
import sys, pathlib, time
import numpy as np
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess, ROOT
from kt_tess_model import fit_sector

OUT = ROOT / "tess_sector_fits.csv"
P0 = {"349202681": 9.04, "453535118": 3.48}
PP = {"349202681": (4.0, 4.0), "453535118": (2.55, 2.55)}
rows = []
if OUT.exists():
    rows = pd.read_csv(OUT).to_dict("records")

def already(tic, prov, sec, kind):
    return any(str(r["tic"]) == tic and r["prov"] == prov and int(r["sector"]) == sec and r["kind"] == kind for r in rows)

def add_row(tic, rec, kind, y, p, note=""):
    r2 = dict(rec)
    r2["y"] = y
    out, res = fit_sector(r2, P0[tic], p_init=p, fix_p=True)
    row = dict(tic=tic, prov=rec["prov"], sector=int(rec["sector"]), kind=kind, note=note)
    for k in ["n", "resid_sigma", "b0", "b1", "b2", "d_p", "e_d_p", "h_p", "e_h_p", "fwhm_p_h", "e_fwhm_p_h",
              "d_s", "e_d_s", "h_s", "e_h_s", "fwhm_s_h", "e_fwhm_s_h", "P_local", "e_P", "T_p", "e_T_p", "T_s", "e_T_s",
              "p_p", "p_s", "texp_s", "tmean", "t_first", "t_last"]:
        row[k] = out[k]
    rows.append(row)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("%s %-9s S%-3d %-10s dp=%.5f+-%.5f FWHMp=%.3f+-%.3f ds=%.5f+-%.5f FWHMs=%.3f+-%.3f P=%.6f+-%.6f sig=%.5f n=%d" % (
        tic, rec["prov"], rec["sector"], kind, out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["e_fwhm_p_h"],
        out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["e_fwhm_s_h"], out["P_local"], out["e_P"], out["resid_sigma"], out["n"]), flush=True)

for tic in ["349202681", "453535118"]:
    recs = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=True)
    for rec in recs:
        prov, sec = rec["prov"], int(rec["sector"])
        if prov == "QLP":
            kind = "SAP_FLUX"
            if not already(tic, prov, sec, kind):
                add_row(tic, rec, kind, rec["y"], PP[tic])
            kind = rec["alt_kind"]
            if not already(tic, prov, sec, kind):
                add_row(tic, rec, kind, rec["y_alt"], PP[tic])
        elif prov == "TESS-SPOC":
            kind = "PDCSAP_FLUX"
            if not already(tic, prov, sec, kind):
                add_row(tic, rec, kind, rec["y"], PP[tic])
            kind = "SAP_FLUX"
            if not already(tic, prov, sec, kind):
                add_row(tic, rec, kind, rec["y_sap"], PP[tic])
        elif prov == "TGLC":
            for kind, key in [("cal_psf_flux", "y"), ("cal_aper_flux", "y_alt")]:
                if key not in rec:
                    continue
                if not already(tic, prov, sec, kind):
                    add_row(tic, rec, kind, rec[key], PP[tic])
print("done")
