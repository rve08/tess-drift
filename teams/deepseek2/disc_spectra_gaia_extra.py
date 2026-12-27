import requests, time, io, os, pandas as pd
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
IDS='5404908173836312448,427087807010098048'
OUT='cache/disc_spectra/gaia'
os.makedirs(OUT,exist_ok=True)

def q(sql, tries=4):
    for k in range(tries):
        try:
            r=requests.post(TAP,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
            if r.status_code==200 and not r.text.lstrip().startswith('<'):
                return pd.read_csv(io.StringIO(r.text)), r.text
            print('  retry',k,r.status_code,r.text[:120].replace('\n',' '))
        except Exception as e:
            print('  err',k,repr(e)[:120])
        time.sleep(4+4*k)
    return None, ''

sqls = {
 'gaia_source_key': "SELECT source_id,ruwe,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,radial_velocity,radial_velocity_error,rv_nb_transits,rv_expected_sig_to_noise,rv_chisq_pvalue,rv_amplitude_robust,rv_renormalised_gof,phot_variable_flag,astrometric_excess_noise,astrometric_excess_noise_sig,astrometric_gof_al FROM gaiadr4.gaia_source WHERE source_id IN (%s)" % IDS,
 'all_source_flags': "SELECT * FROM gaiadr4.all_source_flags WHERE source_id IN (%s)" % IDS,
 'xp_summary': "SELECT * FROM gaiadr4.xp_summary WHERE source_id IN (%s)" % IDS,
 'vari_yso': "SELECT * FROM gaiadr4.vari_yso WHERE source_id IN (%s)" % IDS,
 'vari_eclipsing_binary': "SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (%s)" % IDS,
 'vari_classifier_result': "SELECT * FROM gaiadr4.vari_classifier_result WHERE source_id IN (%s)" % IDS,
 'vari_rotation_modulation': "SELECT * FROM gaiadr4.vari_rotation_modulation WHERE source_id IN (%s)" % IDS,
 'ap_emission_count': "SELECT count(*) AS n FROM gaiadr4.ap_emission WHERE source_id IN (%s)" % IDS,
}
for tag,sql in sqls.items():
    print('\n====',tag,'====')
    df,text=q(sql)
    if df is None:
        print('FAILED'); continue
    print(df.shape)
    if len(df):
        print(df.to_string(max_colwidth=160)[:5000] if df.shape[1]<60 else df.iloc[:, :30].to_string(max_colwidth=120)[:5000])
    p=os.path.join(OUT,'extra_'+tag+'.csv'); df.to_csv(p,index=False)
