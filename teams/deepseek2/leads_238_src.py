import requests,time
sql="SELECT source_id,ra,dec,parallax,parallax_error,phot_g_mean_mag,bp_rp,ruwe,astrometric_excess_noise,astrometric_excess_noise_sig,astrometric_gof_al,astrometric_n_good_obs_al,ipd_frac_multi_peak,ipd_frac_high_gof,blended,non_single_star,rv_nb_transits,radial_velocity,radial_velocity_error,phot_variable_flag,phot_variable_best_class,teff,logg,distance_gspphot FROM gaiadr4.gaia_source WHERE source_id=4643798187526053632"
for k in range(3):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
 print(k,r.status_code,len(r.text),r.text[:800])
 if r.status_code==200: open('teams/deepseek2/cache/gaia/lead_238878215_gaia_source.csv','w',encoding='utf-8').write(r.text); break
 time.sleep(10)
