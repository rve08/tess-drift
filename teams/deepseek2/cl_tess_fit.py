"""48-ds2-a: per-sector inner-binary eclipse fits for all nine leads (own model from kt_tess_model)."""
import sys, pathlib, time
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT
from kt_tess_model import fit_sector
OUT = ROOT / "tess_sector_fits.csv"
INFO = info()
rows = pd.read_csv(OUT).to_dict("records") if OUT.exists() else []
have = set((str(r["tic"]), r["prov"], int(r["sector"])) for r in rows)
for tic in ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]:
    P0 = float(INFO[tic]["P_in"]); prim = primary_tess(tic)
    for rec in prim:
        if (tic, rec["prov"], int(rec["sector"])) in have:
            continue
        t0 = time.time()
        try:
            out, res = fit_sector(rec, P0, p_init=(2.2, 2.2), fix_p=False)
            row = dict(tic=tic, prov=rec["prov"], sector=int(rec["sector"]), kind=rec["flux_kind"])
            for k in ["n","resid_sigma","b0","b1","b2","d_p","e_d_p","h_p","e_h_p","fwhm_p_h","e_fwhm_p_h","d_s","e_d_s","h_s","e_h_s","fwhm_s_h","e_fwhm_s_h","P_local","e_P","T_p","e_T_p","T_s","e_T_s","p_p","p_s","texp_s","tmean","t_first","t_last"]:
                row[k] = out[k]
            rows.append(row); pd.DataFrame(rows).to_csv(OUT, index=False)
            print("%s %-9s S%-3d n=%5d ok=%s sig=%.4f dp=%.4f+-%.4f FWHMp=%.3fh [p=%.2f] ds=%.4f+-%.4f FWHMs=%.3fh [p=%.2f] Pl=%.5f+-%.5f (%.1fs)" % (
                tic, rec["prov"], rec["sector"], out["n"], out["success"], out["resid_sigma"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["p_p"], out["d_s"], out["e_d_s"], out["fwhm_s_h"], out["p_s"], out["P_local"], out["e_P"], time.time()-t0), flush=True)
        except Exception as e:
            print("ERROR", tic, rec["prov"], rec["sector"], repr(e)[:200], flush=True)
print("done")
