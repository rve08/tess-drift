import sys, pathlib, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess
from kt_tess_model import fit_sector

def show(tag, out):
    print(tag, "n=%d sig=%.5f df_p=%.5f+-%.5f h_p=%.4f+-%.4f h fwhm_p=%.3f+-%.3f  d_s=%.5f+-%.5f fwhm_s=%.3f+-%.3f  P_local=%.6f+-%.6f p_p=%s p_s=%s  b1=%.5f b2=%.3g" % (
        out["n"], out["resid_sigma"], out["d_p"], out["e_d_p"], out["h_p"], out["e_h_p"], out["fwhm_p_h"], out["e_fwhm_p_h"],
        out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["e_fwhm_s_h"], out["P_local"], out["e_P"], round(out["p_p"], 2), round(out["p_s"], 2), out["b1"], out["b2"]))

for tic, P0, want in [("349202681", 9.04, [("QLP", 61), ("QLP", 88), ("QLP", 7), ("QLP", 34)]), ("453535118", 3.48, [("TESS-SPOC", 65), ("TESS-SPOC", 38), ("TESS-SPOC", 11), ("QLP", 99)])]:
    recs = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False)
    for prov, sec in want:
        rec = [r for r in recs if r["prov"] == prov and r["sector"] == sec][0]
        g = [r for r in recs if r["prov"] == prov and r["sector"] == sec][0]
        for fp in [False, True]:
            t0 = time.time()
            pi = (3.0, 2.0) if tic == "349202681" else (1.6, 1.6)
            out, res = fit_sector(rec, P0, p_init=pi, fix_p=fp)
            show("%s S%-3d %-9s fixp=%d (%.1fs)" % (tic, sec, prov, fp, time.time() - t0), out)
