import sys, pathlib, time
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT
from kt_tess_model import fit_sector
P_TRUE = 16.00461
rows = []
print("TIC 19492883 TRUE TESS PERIOD", P_TRUE)
for rec in primary_tess("19492883"):
    for mode, fp, pi in [("free", False, (3.0, 3.0)), ("fixed3", True, (3.0, 3.0))]:
        try:
            out, _ = fit_sector(rec, P_TRUE, p_init=pi, fix_p=fp, h_init=(1.6 / 24, 1.2 / 24), fix_P=True)
            print("  S%-3d %-7s cad%4.0f n=%5d ok=%s sig=%.5f dp=%.5f+-%.5f FWHMp=%.3fh p=%.2f ds=%.5f+-%.5f FWHMs=%.3fh p=%.2f Tp=%.3f Ts=%.3f" % (
                rec["sector"], mode, out["texp_s"], out["n"], out["success"], out["resid_sigma"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["p_p"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["p_s"], out["T_p"], out["T_s"]))
            rows.append(dict(tic="19492883", prov=rec["prov"], sector=rec["sector"], mode=mode, **{k: out[k] for k in out}))
        except Exception as e:
            print("  ERROR", rec["sector"], mode, repr(e)[:200])
pd.DataFrame(rows).to_csv(ROOT / "tess_19492883_trueP_fits.csv", index=False)
