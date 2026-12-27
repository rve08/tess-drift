import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess
from kt_tess_model import fit_sector
tic = "349202681"; P0 = 9.04
recs = load_tess(tic)
for pi in [(3.0, 3.0), (3.5, 4.0), (4.0, 4.0), (4.0, 5.0), (5.0, 5.0)]:
    print("=== p fixed", pi)
    for sec in [7, 34, 61, 88]:
        rec = [r for r in recs if r["prov"] == "QLP" and r["sector"] == sec][0]
        out, _ = fit_sector(rec, P0, p_init=pi, fix_p=True)
        print("  S%-3d dp=%.5f hp=%.4f FWHMp=%.3f  ds=%.5f FWHMs=%.3f  sig=%.5f  P=%.6f" % (sec, out["d_p"], out["h_p"], out["fwhm_p_h"], out["d_s"], out["fwhm_s_h"], out["resid_sigma"], out["P_local"]))
