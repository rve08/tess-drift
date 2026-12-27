"""Fixed-shape per-sector fits for the two changing-eclipse leads."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, load_tess, info, ROOT
from kt_tess_model import fit_sector
INFO = info()
rows = []
print("==== TIC 19492883 (QLP primary, p_p=4.0,p_s=3.0,h_init 1.25h/0.95h)")
for rec in primary_tess("19492883"):
    out, _ = fit_sector(rec, float(INFO["19492883"]["P_in"]), p_init=(4.0, 3.0), fix_p=True, h_init=(1.25 / 24, 0.95 / 24), fix_P=True)
    print("  S%-3d cad%4.0f n=%5d dp=%.5f+-%.5f FWHMp=%.3f+-%.3f  ds=%.5f+-%.5f FWHMs=%.3f+-%.3f P=%.5f sig=%.5f" % (
        rec["sector"], out["texp_s"], out["n"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["e_fwhm_p_h"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["e_fwhm_s_h"], out["P_local"], out["resid_sigma"]))
    rows.append(dict(tic="19492883", prov=rec["prov"], sector=rec["sector"], pshape="4.0/3.0", **{k: out[k] for k in ["n","texp_s","d_p","e_d_p","fwhm_p_h","e_fwhm_p_h","d_s","e_d_s","fwhm_s_h","e_fwhm_s_h","P_local","e_P","T_p","e_T_p","T_s","e_T_s","resid_sigma","tmean","t_first","t_last"]}))
print("==== TIC 455509774 (SPOC 120s PDCSAP, p_p=2.1,p_s=2.3,h_init 3.4h/3.5h)")
for rec in load_tess("455509774", prov_filter=["SPOC"]):
    out, _ = fit_sector(rec, float(INFO["455509774"]["P_in"]), p_init=(2.1, 2.3), fix_p=True, h_init=(3.4 / 24, 3.5 / 24), fix_P=True)
    print("  S%-3d cad%4.0f n=%5d dp=%.5f+-%.5f FWHMp=%.3f+-%.3f  ds=%.5f+-%.5f FWHMs=%.3f+-%.3f P=%.6f sig=%.5f" % (
        rec["sector"], out["texp_s"], out["n"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["e_fwhm_p_h"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["e_fwhm_s_h"], out["P_local"], out["resid_sigma"]))
    rows.append(dict(tic="455509774", prov=rec["prov"], sector=rec["sector"], pshape="2.1/2.3", **{k: out[k] for k in ["n","texp_s","d_p","e_d_p","fwhm_p_h","e_fwhm_p_h","d_s","e_d_s","fwhm_s_h","e_fwhm_s_h","P_local","e_P","T_p","e_T_p","T_s","e_T_s","resid_sigma","tmean","t_first","t_last"]}))
pd.DataFrame(rows).to_csv(ROOT / "lead_fits_fixed.csv", index=False)
print("saved lead_fits_fixed.csv")
