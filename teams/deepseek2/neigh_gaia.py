import sys; sys.path.insert(0,'teams/deepseek2')
import io, pandas as pd
import gaia_get as gg
sql=("SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,"
     "phot_variable_flag,astrometric_gof_al,astrometric_n_good_obs_al,ipd_frac_multi_peak,"
     "ipd_frac_odd_win,ipd_frac_high_gof,blended,tentative_parallax_bias "
     "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',287.828098,42.457335,0.01))")
s=gg.query(sql,'neighbours_10arcs.csv')
d=pd.read_csv(io.StringIO(s)); print('rows',len(d)); print(d.sort_values('phot_g_mean_mag').head(20).to_string())
