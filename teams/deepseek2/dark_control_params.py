import requests,time
sql="SELECT source_id,phot_g_mean_mag,phot_g_mean_flux,phot_g_mean_flux_error,phot_g_n_obs,phot_variable_flag,phot_variable_best_class,phot_variable_score,rv_nb_transits,ruwe,astrometric_excess_noise,parallax,teff FROM gaiadr4.gaia_source WHERE source_id=5404908173836312448"
for k in range(5):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text),r.text[:1500]);
 if r.status_code==200: break
 time.sleep(2)
