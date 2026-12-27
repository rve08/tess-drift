"""Cadence-sensitivity check: bin the 200-s TESS sectors to 600 s and 1800 s
and refit with the same eclipse model.  If the early-vs-late depth/width
changes were caused by coarse early cadence, rebinning the late high-cadence
sector would reproduce the early values.  Writes binning_check.csv."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess, ROOT
from kt_tess_model import fit_sector

def rebin(rec, factor):
    t = rec["t"]; y = rec["y"]
    idx = np.floor((t - t[0]) / (rec["texp"] * factor)).astype(int)
    uniq, inv, counts = np.unique(idx, return_inverse=True, return_counts=True)
    tb = np.bincount(inv, weights=t) / counts
    yb = np.bincount(inv, weights=y) / counts
    m = counts == factor  # only complete bins
    r2 = dict(rec)
    r2["t"] = tb[m]; r2["y"] = yb[m]; r2["texp"] = rec["texp"] * factor
    return r2

rows = []
for tic, P0, pi, recs in [("349202681", 9.04, (4.0, 4.0), "QLP"),
                          ("453535118", 3.48, (2.55, 2.55), "TESS-SPOC")]:
    recs_all = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False)
    for prov, sec, kind in ([("QLP", 61, "SAP_FLUX"), ("QLP", 88, "SAP_FLUX"), ("QLP", 7, "SAP_FLUX")] if tic == "349202681" else [("TESS-SPOC", 65, "PDCSAP_FLUX"), ("TESS-SPOC", 11, "PDCSAP_FLUX")]):
        rec = [r for r in recs_all if r["prov"] == prov and r["sector"] == sec][0]
        for factor in [1, 3, 9, 30]:
            if factor == 1:
                r2 = rec
            else:
                if rec["texp"] * 86400 < 200 * factor * 0.9 and factor > 1:
                    # cannot get 1800s bins from 1800s data
                    if factor != 1 and rec["texp"] * 86400 > 200 * factor * 0.99 and sec == 7:
                        pass
                r2 = rebin(rec, factor)
            if len(r2["t"]) < 80:
                continue
            out, _ = fit_sector(dict(tic=tic, prov=prov, sector=sec, t=r2["t"], y=r2["y"], texp=r2["texp"]), P0, p_init=pi, fix_p=True)
            rows.append(dict(tic=tic, prov=prov, sector=sec, bin_s=r2["texp"] * 86400, n=out["n"], d_p=out["d_p"], e_d_p=out["e_d_p"], fwhm_p_h=out["fwhm_p_h"], e_fwhm_p_h=out["e_fwhm_p_h"], d_s=out["d_s"], fwhm_s_h=out["fwhm_s_h"], resid_sigma=out["resid_sigma"]))
            print("%s %s S%-3d bin=%5.0fs n=%5d dp=%.5f+-%.5f FWHMp=%.3f+-%.3f ds=%.5f FWHMs=%.3f sig=%.5f" % (tic, prov, sec, r2["texp"] * 86400, out["n"], out["d_p"], out["e_d_p"], out["fwhm_p_h"], out["e_fwhm_p_h"], out["d_s"], out["fwhm_s_h"], out["resid_sigma"]), flush=True)
pd.DataFrame(rows).to_csv(ROOT / "binning_check.csv", index=False)
