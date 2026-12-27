import sys; sys.path.insert(0,'teams/deepseek2')
import io, pandas as pd
import gaia_get as gg
SID=2061233871414590208
for tab in ['gaia_source','nss_two_body_orbit','nss_masses','nss_multiple_orbits','nss_acceleration_astro']:
    try:
        t=gg.query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={SID}", f"v498_{tab}.csv")
        d=pd.read_csv(io.StringIO(t)); print('===',tab,len(d),'cols',len(d.columns))
        if tab!='gaia_source' and len(d):
            for i,row in d.iterrows():
                print('ROW',i,{k:v for k,v in row.items() if pd.notna(v) and k in ['solution_id','solution_type','original_solution_types','subtype','period','period_error','t_periastron','eccentricity','inclination','arg_periastron','pos_ascending_node','semi_major_axis','significance','gof','flags','megathis','msg']})
                print('all:', [(k,v) for k,v in row.items() if pd.notna(v)][:80])
        if tab=='gaia_source' and len(d):
            r=d.iloc[0]; print({k:r[k] for k in ['source_id','ra','dec','parallax','parallax_error','phot_g_mean_mag','bp_rp','rv_nb_transits','radial_velocity','teff','logg','mass_flame','radius_flame','lum_flame','distance_gspphot'] if k in d.columns})
    except Exception as e: print(tab,'ERR',e)
