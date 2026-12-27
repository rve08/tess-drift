import sys; sys.path.insert(0,'teams/deepseek2'); import gaia_get as gg
for tic,sid in [('249892331',452517621170612352),('143603179',6662483011927900928)]:
 for tab in ['vari_eclipsing_binary','vari_summary']:
  try:
   t=gg.query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={sid}",f"short_{tic}_{tab}.csv")
   print('\n===',tic,tab); print(t[:4000])
  except Exception as e: print(tic,tab,'ERR',repr(e)[:150])
