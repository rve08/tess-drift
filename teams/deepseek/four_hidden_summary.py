"""Summarise the joint fits: final four_hidden.csv and the markdown number tables."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd

import four_hidden_lib as L
import four_hidden_analyze as A
from four_hidden_fakes import forecasts, delay_at, YEAR_DATES

def pct(x, q):
    return float(np.percentile(np.asarray(x, float), q))

def main():
    thetas = json.loads((L.TEAM / "four_hidden_best_theta.json").read_text())
    clock_nine = pd.read_csv(L.TEAM / "clock_nine.csv").set_index("tic")
    rows = []
    for tic in L.TICS:
        x = np.array(thetas[str(tic)], float)
        D = L.StarData(tic, float(clock_nine.loc[tic, "P_in_d"]))
        parts = L.chi2_theta(x, D, want_parts=True)
        d = A.derive(x, D, parts)
        fc = forecasts(x, parts)
        f = pd.read_csv(L.TEAM / f"four_hidden_fakes_{tic}.csv")
        row = dict(tic=tic, n_clock=len(D.tc), n_tess=int(D.ist.sum()), n_rv=len(D.tv), n_astro=len(D.ta))
        row.update({k: v for k, v in d.items() if k not in ("omega_deg", "inc_deg", "node_deg")})
        row["omega_deg"] = d["omega_deg"]; row["inc_fit_deg"] = d["inc_deg"]; row["node_deg"] = d["node_deg"]
        for k, q in (("P", 16), ("P", 50), ("P", 84)):
            pass
        # percentiles from the 500 fakes
        for k in ["P", "e", "Tp", "tilt", "a12", "S", "f_v", "q", "M3", "Mpair", "Mtot", "l3"]:
            lo, med, hi = np.percentile(f[k], [16, 50, 84])
            row[k + "_lo"], row[k + "_med_fake"], row[k + "_hi"] = float(lo), float(med), float(hi)
        for y in (2027, 2028, 2030):
            for sfx in ("mid_s", "min_s", "max_s"):
                k = f"oc_{y}_{sfx}"
                lo, med, hi = np.percentile(f[k], [16, 50, 84])
                row[k] = fc[k]; row[k + "_lo"] = float(lo); row[k + "_med_fake"] = float(med); row[k + "_hi"] = float(hi)
        # linear ephemeris coefficients (g band, non-TESS)
        row["linear_c0_s"] = float(parts["coc"][0])
        row["linear_c1_s_per_1000d"] = float(parts["coc"][1])
        row["band_V_offset_s"] = float(parts["coc"][2])
        row["tess_offset_s"] = float(parts["coc"][3])
        # calendar date of periastron
        try:
            from astropy.time import Time
            row["T_peri_date"] = Time(2457000.0 + row["Tp"], format="jd", scale="tdb").iso[:10]
        except Exception:
            row["T_peri_date"] = ""
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(L.TEAM / "four_hidden.csv", index=False)

    # print a compact table
    pd.set_option("display.width", 260)
    cols = ["tic", "P_d", "e", "Tp", "tilt", "a12", "S", "f_v", "M3", "Mpair", "l3"]
    print(out[["tic", "P", "P_lo", "P_hi", "e", "e_lo", "e_hi", "Tp", "Tp_lo", "Tp_hi", "T_peri_date"]].round(3).to_string(index=False))
    print(out[["tic", "tilt", "tilt_lo", "tilt_hi", "a12", "a12_lo", "a12_hi", "S", "S_lo", "S_hi", "f_v", "f_v_lo", "f_v_hi"]].round(3).to_string(index=False))
    print(out[["tic", "M3", "M3_lo", "M3_hi", "Mpair", "Mpair_lo", "Mpair_hi", "Mtot", "l3", "l3_lo", "l3_hi", "K_obs", "K12"]].round(3).to_string(index=False))
    print(out[["tic", "chi2", "chi2_c", "chi2_v", "chi2_a", "ratio_to_light_weighted", "linear_c0_s", "linear_c1_s_per_1000d"]].round(2).to_string(index=False))
    for y in (2027, 2028, 2030):
        print(out[["tic", f"oc_{y}_mid_s", f"oc_{y}_mid_s_lo", f"oc_{y}_mid_s_hi", f"oc_{y}_min_s", f"oc_{y}_max_s"]].round(1).to_string(index=False))

if __name__ == "__main__":
    main()
