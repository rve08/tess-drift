import pandas as pd, glob, os
D = 'cache/disc_spectra/gaia'
for f in ['gaia_source.csv', 'ap_xp.csv', 'ap_xp_supp.csv', 'ap_rvs.csv', 'ap_class.csv', 'nss_two_body_orbit.csv', 'vari_rad_vel_statistics.csv']:
    p = os.path.join(D, f)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        continue
    df = pd.read_csv(p)
    print('\n====', f, df.shape, '====')
    for i, row in df.iterrows():
        print('--- source', row['source_id'])
        for k, v in row.items():
            if k == 'source_id' or pd.isna(v):
                continue
            sv = str(v)
            if f == 'gaia_source.csv' and k not in ['ra','dec','parallax','parallax_error','pmra','pmra_error','pmdec','pmdec_error',
                'phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','bp_rp','bp_g','g_rp','phot_g_mean_flux','phot_g_mean_flux_error',
                'phot_g_n_obs','phot_bp_n_obs','phot_rp_n_obs','ruwe','ra_dec_corr','ra_parallax_corr','ra_pmra_corr','ra_pmdec_corr',
                'dec_parallax_corr','dec_pmra_corr','dec_pmdec_corr','parallax_pmra_corr','parallax_pmdec_corr','pmra_pmdec_corr',
                'radial_velocity','radial_velocity_error','rv_nb_transits','rv_expected','rv_template_teff','rv_chisq_pvalue',
                'rv_amplitude_robust','rv_renormalised_gof','rv_method_used','phot_variable_flag','non_single_star','has_xp_continuous',
                'has_xp_sampled','has_rvs','has_epoch_photometry','has_epoch_rv','ref_epoch','designation','grvs_mag','rv_visibility_periods_used']:
                continue
            print(' ', k, '=', sv[:260])
