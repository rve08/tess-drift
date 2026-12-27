import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info
from kt_tess_model import fit_sector
P = float(info()["66033395"]["second_period"])
print("TIC 66033395 fitted at P2 =", P)
for rec in primary_tess("66033395"):
    out, _ = fit_sector(rec, P, p_init=(2.5, 2.5), fix_p=False, h_init=(2.5 / 24, 2.5 / 24), fix_P=True)
    print(" S%-3d cad%4.0f n=%5d ok=%s sig=%.5f dp=%.5f+-%.5f FWHMp=%.3fh p=%.2f ds=%.5f+-%.5f FWHMs=%.3fh p=%.2f Tp=%.4f Ts=%.4f" % (rec["sector"], out["texp_s"], out["n"], out["success"], out["resid_sigma"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["p_p"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["p_s"], out["T_p"], out["T_s"]))
