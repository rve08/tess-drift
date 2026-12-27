import sys; sys.path.insert(0,'teams/deepseek2')
import io,pandas as pd
import gaia_get as gg
for tic,sid in [('238878215',4643798187526053632),('76748236',5422833168287906048)]:
    print('\n===== DR3',tic)
    for tab in ['gaia_source','nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro']:
        try:
            t=gg.query(f"SELECT * FROM gaiadr3.{tab} WHERE source_id={sid}", f"dr3_{tic}_{tab}.csv")
            d=pd.read_csv(io.StringIO(t)); print(tab,len(d),list(d.columns)[:8])
            if len(d):
                for i,row in d.iloc[:3].iterrows():
                    print('  ',{k:v for k,v in row.items() if pd.notna(v) and k in ['source_id','period','period_error','t_periastron','eccentricity','inclination','arg_periastron','pos_ascending_node','semi_major_axis','significance','gof','flags','ruwe','astrometric_excess_noise','non_single_star','rv_amplitude_robust','rv_chisq_pvalue','first_derivative_velocity','second_derivative_velocity','solution_type','subtype']})
        except Exception as e: print(tab,'ERR',repr(e)[:200])
