import sys,io,pandas as pd
sys.path.insert(0,'teams/deepseek2'); import gaia_get as gg
sid=1383708278019279616
for rel in ['gaiadr4','gaiadr3']:
 for tab in ['gaia_source','nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro','nss_masses']:
  try:
   t=gg.query(f'SELECT * FROM {rel}.{tab} WHERE source_id={sid}',f'kill219_{rel}_{tab}.csv'); print('\n===',rel,tab,len(t)); print(t[:2500])
  except Exception as e: print('ERR',rel,tab,repr(e)[:200])
