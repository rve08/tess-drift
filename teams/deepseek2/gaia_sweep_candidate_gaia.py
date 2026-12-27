import requests, io, time, pandas as pd
T='https://gea.esac.esa.int/tap-server/tap/sync'
ids=[5593826360487373696,4072838768640644480,5855973129695164160,5867571293757941632,1992612216849040640,4144848499567925120,3051609624280753664,427087807010098048,5404908173836312448,5696831087980507136]
qs={
 'eb': "SELECT source_id,frequency,frequency_error,derived_primary_ecl_phase,derived_primary_ecl_duration,derived_primary_ecl_depth,derived_secondary_ecl_phase,derived_secondary_ecl_depth,global_ranking,sample_classification,classification_score FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (%s)" % ','.join(map(str,ids)),
 'class': "SELECT source_id,classifier_best_class_name,classifier_best_class_prob,prob_ecl,prob_ea_eb,prob_ell,prob_lpv,prob_rr,prob_yso,prob_s,prob_solarlike FROM gaiadr4.vari_classifier_result WHERE source_id IN (%s)" % ','.join(map(str,ids)),
 'flags': "SELECT source_id,phot_variable_best_class,phot_variable_score,has_epoch_photometry,in_ap_xp,in_ap_emission FROM gaiadr4.all_source_flags WHERE source_id IN (%s)" % ','.join(map(str,ids)),
 'src': "SELECT source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,radial_velocity FROM gaiadr4.gaia_source WHERE source_id IN (%s)" % ','.join(map(str,ids)),
}
for name,sql in qs.items():
    for k in range(4):
        try:
            r=requests.post(T,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
            if r.status_code==200 and not r.text.lstrip().startswith('<'): break
        except Exception as e: pass
        time.sleep(3+k*3)
    print('\n===',name,r.status_code,'==='); print(r.text[:6000]); open('gaia_sweep_candidate_%s.csv'%name,'w',encoding='utf-8').write(r.text)
