import sys; sys.path.insert(0,'teams/deepseek2')
import io,pandas as pd
import gaia_get as gg
for tic,sid in [('238878215',4643798187526053632),('76748236',5422833168287906048)]:
    try:
        t=gg.query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={sid}", f"lead_{tic}_gaia_source.csv")
        d=pd.read_csv(io.StringIO(t)); r=d.iloc[0]
        print('\n===',tic,len(d))
        for k in ['source_id','ra','dec','parallax','parallax_error','ruwe','phot_g_mean_mag','bp_rp','phot_variable_flag','phot_variable_best_class','astrometric_excess_noise','astrometric_excess_noise_sig','astrometric_gof_al','astrometric_n_good_obs_al','ipd_frac_multi_peak','ipd_frac_high_gof','blended','non_single_star','rv_nb_transits','radial_velocity','radial_velocity_error','rv_method_used','rv_assumed_sb2','fraction_double_lined','rv_expected_sig_to_noise','rv_renormalised_gof','rv_amplitude_robust','rv_chisq_pvalue','rv_single_outlier_probability','teff','logg','mh','distance_gspphot','ag','ebpminrp','pmra','pmdec']:
            if k in d.columns: print(' ',k,'=',r[k])
    except Exception as e: print(tic,'ERR',e)
