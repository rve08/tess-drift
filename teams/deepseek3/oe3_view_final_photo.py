import pandas as pd
D="cache/odd_eclipses/seven_dips/"
d=pd.read_csv(D+"dip_photometry.csv",dtype={"tic":str})
print(d[["tic","t_dip","aperture_rad","n_in","depth","depth_err","z","t_start_gap","t_end_gap"]].to_string(index=False,float_format=lambda x:f"{x:.4g}"))
print("\nDIFF"); print(pd.read_csv(D+"dip_diffimage.csv").to_string(index=False))
print("\nLINEUPS"); print(pd.read_csv(D+"lineups_nearest.csv")[["tic","dip_btjd","u","lineup_btjd","lineup_sigma_d","dt_days","z","p_rand","p_rand_3sigma"]].to_string(index=False,float_format=lambda x:f"{x:.3g}"))
