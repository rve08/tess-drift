import requests
for tic,c in [('249892331','38.450178 53.535560'),('143603179','284.963662 -47.196586')]:
 print('\n===',tic)
 for cat in ['B/vsx/vsx','B/wds/wds','B/msc/msc']:
  r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':cat,'-c':c,'-c.rs':'60','-out':'*'},timeout=60)
  lines=[l for l in r.text.splitlines() if l and not l.startswith('#') and not l.startswith('---') and not l.startswith(' ')]
  print(cat,r.status_code,'lines',len(lines));
  for l in lines[:5]: print(' ',l[:300])
