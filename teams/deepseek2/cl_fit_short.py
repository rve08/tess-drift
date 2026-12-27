"""Refit short-period stars whose default HWHM initial guess was below the model bound."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT
from kt_tess_model import fit_sector
INFO = info()
for tic, hinit in [("242294505", (0.035, 0.025)), ("80379953", (0.04, 0.03))]:
    P0 = float(INFO[tic]["P_in"]); print("\n====", tic, P0)
    for rec in primary_tess(tic):
        for fp in [False, True]:
            try:
                out, _ = fit_sector(rec, P0, p_init=(2.5, 2.5), fix_p=fp, h_init=hinit, fix_P=True)
                print("  S%-3d %-9s fp=%d ok=%s sig=%.5f dp=%.5f+-%.5f FWHMp=%.3fh p=%.2f ds=%.5f+-%.5f FWHMs=%.3fh p=%.2f Tp=%.4f Ts=%.4f" % (rec["sector"], rec["prov"], fp, out["success"], out["resid_sigma"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["p_p"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["p_s"], out["T_p"], out["T_s"]))
            except Exception as e:
                print("  ERROR", rec["sector"], fp, repr(e)[:160])
