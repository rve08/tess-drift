from r3_tap import *
wanted=TICS+['167692429','364186197','220430912','155894704']
pilot=[r for r in read('../../data/pilot.csv') if r['tic'] in wanted]
cones=' OR '.join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{s['ra']},{s['dec']},0.004))" for s in pilot)
if __name__=='__main__':
    queries={'fields':f"SELECT source_id,ra,dec,phot_g_mean_mag,parallax,pmra,pmdec FROM gaiadr4.gaia_source WHERE {cones}",
      'schema':"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.nss%'",
      'metadata':"SELECT column_name,unit,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit' AND column_name IN ('t_periastron','period','inclination','flags','arg_periastron','semi_major_axis')"}
    for k,q in queries.items():
        try:
            if not (folder/(k+'.csv')).exists():tap(q,k,True)
        except Exception as e:print(k,str(e)[:320])
    if (folder/'fields.csv').exists():
        ids=','.join(r['source_id'] for r in read(folder/'fields.csv'))
        for tab in ['nss_two_body_orbit','nss_acceleration_astro']:
            try:tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})",tab,True)
            except Exception as exc:print(str(exc)[:400])
