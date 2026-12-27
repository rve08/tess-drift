import pandas as pd, numpy as np
d = pd.read_csv("teams/deepseek2/cache/kill_two_tippers/tess_sector_fits.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50)
for tic in ["349202681", "453535118"]:
    print("=====", tic)
    x = d[d.tic.astype(str) == tic].copy()
    print(x[["prov", "sector", "kind", "d_p", "e_d_p", "d_s", "e_d_s", "fwhm_p_h", "e_fwhm_p_h", "fwhm_s_h", "e_fwhm_s_h", "P_local", "e_P", "T_p", "e_T_p", "T_s", "e_T_s"]].to_string(index=False, float_format=lambda v: "%.6g" % v))
    prim = x[(x.prov == "TESS-SPOC") & (x.kind == "PDCSAP_FLUX")] if tic == "453535118" else x[(x.prov == "QLP") & (x.kind == "SAP_FLUX")]
    if tic == "453535118":
        prim = pd.concat([prim, x[(x.prov == "QLP") & (x.kind == "SAP_FLUX") & (x.sector >= 99)]]).sort_values("sector")
    print(" PRIMARY TIMES")
    for _, r in prim.iterrows():
        P = r.P_local
        dphi = ((r.T_s - r.T_p) / P + 0.5) % 1.0 - 0.5
        print("  S%-3d %-9s Tp=%.5f+-%.5f Ts=%.5f+-%.5f P=%.6f dphi=%.4f (%.1f min)" % (r.sector, r.prov, r.T_p, r.e_T_p, r.T_s, r.e_T_s, P, dphi, dphi * P * 1440))
