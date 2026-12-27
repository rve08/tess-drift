import pandas as pd
d = pd.read_csv("four_hidden.csv").set_index("tic")

def rng(k, dec):
    fmt = "{:." + str(dec) + "f}"
    if k + "_lo" not in d.columns:
        return d[k].apply(lambda v: fmt.format(v))
    return d.apply(lambda r: fmt.format(r[k]) + " (" + fmt.format(r[k + "_lo"]) + "-" + fmt.format(r[k + "_hi"]) + ")", axis=1)

for k, dec in [("P", 0), ("e", 3), ("Tp", 1), ("tilt", 1), ("a12", 2), ("S", 3), ("f_v", 2),
               ("M3", 2), ("Mpair", 2), ("Mtot", 2), ("l3", 3), ("K12", 1), ("K_obs", 1),
               ("ratio_to_light_weighted", 2)]:
    print(k)
    print(rng(k, dec).to_string())
print("Tperi dates")
print(d.T_peri_date.to_string())
for y in [2027, 2028, 2030]:
    print(y, "mid")
    print(d.apply(lambda r: f"{r[f'oc_{y}_mid_s']:.0f} ({r[f'oc_{y}_mid_s_lo']:.0f} to {r[f'oc_{y}_mid_s_hi']:.0f})", axis=1).to_string())
    print(y, "range")
    print(d.apply(lambda r: f"{r[f'oc_{y}_min_s']:.0f} to {r[f'oc_{y}_max_s']:.0f}", axis=1).to_string())
print("alt laps")
print(pd.read_csv("four_hidden_alt_laps.csv").round(1).to_string(index=False))
