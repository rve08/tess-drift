import sys,io,pandas as pd
sys.path.insert(0,'teams/deepseek2'); import gaia_get as gg
sid=2965942309670860288
for tab in ['gaia_source','nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro']:
 try:
  t=gg.query(f'SELECT * FROM gaiadr4.{tab} WHERE source_id={sid}',f'kill933_dr4_{tab}.csv'); print('\n',tab,len(t)); print(t[:1500])
 except Exception as e: print('ERR',tab,repr(e)[:120])
